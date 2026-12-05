"""Rendezvény és felelősei (REQ-001, REQ-004). A felelősök külön táblában: a nyilvános
lekérdezés ezt a táblát nem olvassa, így személyes adat szerkezetileg nem kerülhet ki (NFR-03)."""

import enum
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    String,
    Table,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Alap, letrehozva_oszlop
from app.modulok.jogosultsag.models import Egyseg


class Allapot(enum.StrEnum):
    """ADR-0006: közös karbantartás, jóváhagyás nélkül (a régi öt állapot: 0006-os migráció)."""

    piszkozat = "piszkozat"
    kozzetett = "kozzetett"
    lemondott = "lemondott"


class Lathatosag(enum.StrEnum):
    nyilvanos = "nyilvanos"
    egyetemi = "egyetemi"
    egysegen_beluli = "egysegen_beluli"


class Tema(Alap):
    """REQ-204: az egyetemi honlap témái (Egyetemi élet, Fenntarthatóság, Kultúra, Tudomány, Sport)."""

    __tablename__ = "tema"
    id: Mapped[int] = mapped_column(primary_key=True)
    nev: Mapped[str] = mapped_column(String(100), unique=True)


class Campus(Alap):
    """REQ-205: a rendezvény helyszínét adó campus (Veszprém, Ajka, Nagykanizsa, Zalaegerszeg)."""

    __tablename__ = "campus"
    id: Mapped[int] = mapped_column(primary_key=True)
    nev: Mapped[str] = mapped_column(String(100), unique=True)


rendezveny_tema = Table(
    "rendezveny_tema",
    Alap.metadata,
    Column("rendezveny_id", ForeignKey("rendezveny.id", ondelete="CASCADE"), primary_key=True),
    Column("tema_id", ForeignKey("tema.id", ondelete="RESTRICT"), primary_key=True, index=True),
)
rendezveny_campus = Table(
    "rendezveny_campus",
    Alap.metadata,
    Column("rendezveny_id", ForeignKey("rendezveny.id", ondelete="CASCADE"), primary_key=True),
    Column("campus_id", ForeignKey("campus.id", ondelete="RESTRICT"), primary_key=True, index=True),
)


class Rendezveny(Alap):
    __tablename__ = "rendezveny"
    __table_args__ = (
        CheckConstraint("befejezes > kezdes", name="befejezes_kesobbi"),  # REQ-003 az adatbázisban is
        Index("ix_rendezveny_kozzetett", "allapot", "lathatosag", "kezdes"),  # nyilvános lista (NFR-01)
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    cim: Mapped[str] = mapped_column(String(200))
    leiras: Mapped[str | None] = mapped_column(Text)
    kezdes: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    befejezes: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    helyszin: Mapped[str] = mapped_column(String(200))
    egyseg_id: Mapped[int] = mapped_column(ForeignKey("egyseg.id"), index=True)
    lathatosag: Mapped[Lathatosag] = mapped_column(Enum(Lathatosag, name="lathatosag"))
    kiemelt: Mapped[bool] = mapped_column(Boolean, default=False)
    megjegyzes: Mapped[str | None] = mapped_column(Text)
    allapot: Mapped[Allapot] = mapped_column(Enum(Allapot, name="allapot"), default=Allapot.piszkozat)
    letrehozo_id: Mapped[int] = mapped_column(ForeignKey("felhasznalo.id"))
    letrehozva: Mapped[datetime] = letrehozva_oszlop()
    kozzetevo_id: Mapped[int | None] = mapped_column(ForeignKey("felhasznalo.id"))
    kozzeteve: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))  # az első közzététel ideje

    egyseg: Mapped[Egyseg] = relationship(lazy="joined")
    temak: Mapped[list[Tema]] = relationship(secondary=rendezveny_tema, order_by=Tema.nev, lazy="selectin")
    campusok: Mapped[list[Campus]] = relationship(
        secondary=rendezveny_campus, order_by=Campus.nev, lazy="selectin"
    )
    modosito_id: Mapped[int | None] = mapped_column(ForeignKey("felhasznalo.id"))
    modositva: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    felelosok: Mapped[list["Felelos"]] = relationship(
        cascade="all, delete-orphan", order_by="Felelos.id", lazy="selectin"
    )
    igenyek = relationship(
        "SzervezesiIgeny", cascade="all, delete-orphan", order_by="SzervezesiIgeny.id", lazy="selectin"
    )
    mediaigenyek = relationship(
        "Mediaigeny",
        back_populates="rendezveny",
        cascade="all, delete-orphan",
        order_by="Mediaigeny.id",
        lazy="selectin",
    )
    dokumentumok = relationship(
        "Dokumentum", cascade="all, delete-orphan", order_by="Dokumentum.id", lazy="selectin"
    )
    kozzetevo = relationship("Felhasznalo", foreign_keys=[kozzetevo_id], lazy="joined")
    modosito = relationship("Felhasznalo", foreign_keys=[modosito_id], lazy="joined")
    letrehozo = relationship("Felhasznalo", foreign_keys=[letrehozo_id], lazy="joined")


class Felelos(Alap):
    __tablename__ = "felelos"
    id: Mapped[int] = mapped_column(primary_key=True)
    rendezveny_id: Mapped[int] = mapped_column(ForeignKey("rendezveny.id", ondelete="CASCADE"), index=True)
    nev: Mapped[str] = mapped_column(String(200))
    email: Mapped[str] = mapped_column(String(320))
