"""Teendő-emlékeztetők (K-11, REQ-211): a jóváhagyási emlékeztető táblája helyett

A jóváhagyás megszűnésével (ADR-0006) az `emlekezteto` tábla tárgytalanná vált; a termékgazda döntése
(K-11) szerint az emlékeztetők a rendezvények teendőihez (szervezési igényeihez) tartoznak.

Revízió: 0007 · Előző: 0006
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_table("emlekezteto")
    op.create_table(
        "teendo_emlekezteto",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("igeny_id", sa.Integer(), nullable=False),
        sa.Column("hatarido", sa.Date(), nullable=False),
        sa.Column("kuldve", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(
            ["igeny_id"],
            ["szervezesi_igeny.id"],
            name=op.f("fk_teendo_emlekezteto_igeny_id_szervezesi_igeny"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_teendo_emlekezteto")),
        sa.UniqueConstraint("igeny_id", "hatarido", name="uq_teendo_emlekezteto_hatarido"),
    )


def downgrade() -> None:
    op.drop_table("teendo_emlekezteto")
    # a régi tábla üresen jön vissza: a jóváhagyási emlékeztetők a 0006 óta nem keletkeztek
    op.create_table(
        "emlekezteto",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("rendezveny_id", sa.Integer(), nullable=False),
        sa.Column("bekuldve", sa.DateTime(timezone=True), nullable=False),
        sa.Column("kuldve", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(
            ["rendezveny_id"],
            ["rendezveny.id"],
            name=op.f("fk_emlekezteto_rendezveny_id_rendezveny"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_emlekezteto")),
        sa.UniqueConstraint("rendezveny_id", "bekuldve", name="uq_emlekezteto_bekuldes"),
    )
