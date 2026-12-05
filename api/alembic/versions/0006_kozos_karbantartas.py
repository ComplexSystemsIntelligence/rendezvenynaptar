"""Közös karbantartás (SPEC 003, ADR-0006): három állapot, témák és campusok, módosítási napló, háttérdokumentumok

Revízió: 0006 · Előző: 0005

Adatmigráció: jovahagyott → kozzetett; bekuldott, visszakuldott → piszkozat (a napló bejegyzéseiben is).
A jóváhagyó szerepkör megszűnik: birtokosai az egység szervezőivé válnak (az egységtagság megmarad,
ez dönti el az egységen belüli rendezvények láthatóságát). Visszaállításkor ez nem állítható vissza.
A SPEC 001 REQ-006 rendezvénytípus-listája megszűnik (helyette témák és campusok).
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0006"
down_revision: str | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TEMAK = ("Egyetemi élet", "Fenntarthatóság", "Kultúra", "Tudomány", "Sport")
CAMPUSOK = ("Veszprém", "Ajka", "Nagykanizsa", "Zalaegerszeg")

FEL = """CASE {o}::text WHEN 'jovahagyott' THEN 'kozzetett' WHEN 'bekuldott' THEN 'piszkozat'
         WHEN 'visszakuldott' THEN 'piszkozat' ELSE {o}::text END"""
LE = """CASE {o}::text WHEN 'kozzetett' THEN 'jovahagyott' ELSE {o}::text END"""


def _enum_csere(nev: str, ertekek: tuple[str, ...], oszlopok: list[tuple[str, str]], kif: str = "{o}::text"):
    op.execute(f"CREATE TYPE {nev}_uj AS ENUM ({', '.join(repr(e) for e in ertekek)})")
    for tabla, oszlop in oszlopok:
        op.execute(
            f"ALTER TABLE {tabla} ALTER COLUMN {oszlop} TYPE {nev}_uj USING ({kif.format(o=oszlop)})::{nev}_uj"
        )
    op.execute(f"DROP TYPE {nev}")
    op.execute(f"ALTER TYPE {nev}_uj RENAME TO {nev}")


def _allapot_csere(ertekek: tuple[str, ...], kifejezes: str) -> None:
    oszlopok = [("rendezveny", "allapot"), ("allapot_naplo", "regi_allapot"), ("allapot_naplo", "uj_allapot")]
    _enum_csere("allapot", ertekek, oszlopok, kifejezes)


def upgrade() -> None:
    tema = op.create_table(
        "tema",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nev", sa.String(length=100), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_tema")),
        sa.UniqueConstraint("nev", name=op.f("uq_tema_nev")),
    )
    campus = op.create_table(
        "campus",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nev", sa.String(length=100), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_campus")),
        sa.UniqueConstraint("nev", name=op.f("uq_campus_nev")),
    )
    op.bulk_insert(tema, [{"nev": n} for n in TEMAK])
    op.bulk_insert(campus, [{"nev": n} for n in CAMPUSOK])
    for nev, cel in (("tema", "tema"), ("campus", "campus")):
        op.create_table(
            f"rendezveny_{nev}",
            sa.Column("rendezveny_id", sa.Integer(), nullable=False),
            sa.Column(f"{cel}_id", sa.Integer(), nullable=False),
            sa.ForeignKeyConstraint(
                ["rendezveny_id"],
                ["rendezveny.id"],
                ondelete="CASCADE",
                name=op.f(f"fk_rendezveny_{nev}_rendezveny_id_rendezveny"),
            ),
            sa.ForeignKeyConstraint(
                [f"{cel}_id"],
                [f"{cel}.id"],
                ondelete="RESTRICT",
                name=op.f(f"fk_rendezveny_{nev}_{cel}_id_{cel}"),
            ),
            sa.PrimaryKeyConstraint("rendezveny_id", f"{cel}_id", name=op.f(f"pk_rendezveny_{nev}")),
        )
        op.create_index(op.f(f"ix_rendezveny_{nev}_{cel}_id"), f"rendezveny_{nev}", [f"{cel}_id"])

    # REQ-006 típuslista megszűnik
    op.drop_constraint("fk_rendezveny_tipus_id_rendezveny_tipus", "rendezveny", type_="foreignkey")
    op.drop_index("ix_rendezveny_tipus_id", table_name="rendezveny")
    op.drop_column("rendezveny", "tipus_id")
    op.drop_table("rendezveny_tipus")

    # jóváhagyó → közzétevő; módosító és módosítás ideje (REQ-202)
    op.alter_column("rendezveny", "jovahagyo_id", new_column_name="kozzetevo_id")
    op.alter_column("rendezveny", "jovahagyva", new_column_name="kozzeteve")
    op.execute(
        "ALTER TABLE rendezveny RENAME CONSTRAINT fk_rendezveny_jovahagyo_id_felhasznalo "
        "TO fk_rendezveny_kozzetevo_id_felhasznalo"
    )
    op.drop_column("rendezveny", "visszakuldes_indoklasa")  # a naplóban (megjegyzés) megmarad
    op.add_column("rendezveny", sa.Column("modosito_id", sa.Integer(), nullable=True))
    op.add_column("rendezveny", sa.Column("modositva", sa.DateTime(timezone=True), nullable=True))
    op.create_foreign_key(
        op.f("fk_rendezveny_modosito_id_felhasznalo"), "rendezveny", "felhasznalo", ["modosito_id"], ["id"]
    )
    op.add_column("allapot_naplo", sa.Column("mezok", sa.ARRAY(sa.String(length=50)), nullable=True))

    _allapot_csere(("piszkozat", "kozzetett", "lemondott"), FEL)

    op.execute("""DELETE FROM szerepkor j WHERE j.szerep = 'jovahagyo' AND EXISTS (
        SELECT 1 FROM szerepkor o WHERE o.felhasznalo_id = j.felhasznalo_id AND o.egyseg_id = j.egyseg_id
        AND o.szerep = 'szervezo')""")
    op.execute("UPDATE szerepkor SET szerep = 'szervezo' WHERE szerep = 'jovahagyo'")
    _enum_csere("szerep", ("szervezo", "kommunikacio", "egysegazda"), [("szerepkor", "szerep")])

    op.create_table(
        "dokumentum",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("rendezveny_id", sa.Integer(), nullable=False),
        sa.Column("fajlnev", sa.String(length=255), nullable=False),
        sa.Column("tipus", sa.String(length=100), nullable=False),
        sa.Column("meret", sa.BigInteger(), nullable=False),
        sa.Column("tarolo_kulcs", sa.String(length=100), nullable=False),
        sa.Column("feltolto_id", sa.Integer(), nullable=False),
        sa.Column("feltoltve", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(
            ["feltolto_id"], ["felhasznalo.id"], name=op.f("fk_dokumentum_feltolto_id_felhasznalo")
        ),
        sa.ForeignKeyConstraint(
            ["rendezveny_id"],
            ["rendezveny.id"],
            ondelete="CASCADE",
            name=op.f("fk_dokumentum_rendezveny_id_rendezveny"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_dokumentum")),
        sa.UniqueConstraint("tarolo_kulcs", name=op.f("uq_dokumentum_tarolo_kulcs")),
    )
    op.create_index(op.f("ix_dokumentum_rendezveny_id"), "dokumentum", ["rendezveny_id"])


def downgrade() -> None:
    op.drop_index(op.f("ix_dokumentum_rendezveny_id"), table_name="dokumentum")
    op.drop_table("dokumentum")
    _allapot_csere(("piszkozat", "bekuldott", "jovahagyott", "visszakuldott", "lemondott"), LE)
    _enum_csere("szerep", ("szervezo", "jovahagyo", "kommunikacio", "egysegazda"), [("szerepkor", "szerep")])
    op.drop_column("allapot_naplo", "mezok")
    op.drop_constraint(op.f("fk_rendezveny_modosito_id_felhasznalo"), "rendezveny", type_="foreignkey")
    op.drop_column("rendezveny", "modositva")
    op.drop_column("rendezveny", "modosito_id")
    op.add_column("rendezveny", sa.Column("visszakuldes_indoklasa", sa.Text(), nullable=True))
    op.execute(
        "ALTER TABLE rendezveny RENAME CONSTRAINT fk_rendezveny_kozzetevo_id_felhasznalo "
        "TO fk_rendezveny_jovahagyo_id_felhasznalo"
    )
    op.alter_column("rendezveny", "kozzeteve", new_column_name="jovahagyva")
    op.alter_column("rendezveny", "kozzetevo_id", new_column_name="jovahagyo_id")
    op.create_table(
        "rendezveny_tipus",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nev", sa.String(length=100), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_rendezveny_tipus"),
        sa.UniqueConstraint("nev", name="uq_rendezveny_tipus_nev"),
    )
    op.add_column("rendezveny", sa.Column("tipus_id", sa.Integer(), nullable=True))
    op.create_index("ix_rendezveny_tipus_id", "rendezveny", ["tipus_id"])
    op.create_foreign_key(
        "fk_rendezveny_tipus_id_rendezveny_tipus", "rendezveny", "rendezveny_tipus", ["tipus_id"], ["id"]
    )
    for nev, cel in (("tema", "tema"), ("campus", "campus")):
        op.drop_index(op.f(f"ix_rendezveny_{nev}_{cel}_id"), table_name=f"rendezveny_{nev}")
        op.drop_table(f"rendezveny_{nev}")
    op.drop_table("campus")
    op.drop_table("tema")
