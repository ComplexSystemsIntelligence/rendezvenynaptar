"""Állapotnapló: ki, mikor, miből mibe (NFR-05)."""

from datetime import datetime

from sqlalchemy import Enum, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Alap, letrehozva_oszlop
from app.modulok.rendezvenyek.models import Allapot


class NaploBejegyzes(Alap):
    __tablename__ = "allapot_naplo"
    id: Mapped[int] = mapped_column(primary_key=True)
    rendezveny_id: Mapped[int] = mapped_column(ForeignKey("rendezveny.id", ondelete="CASCADE"), index=True)
    idopont: Mapped[datetime] = letrehozva_oszlop()
    felhasznalo_id: Mapped[int] = mapped_column(ForeignKey("felhasznalo.id"))
    regi_allapot: Mapped[Allapot] = mapped_column(Enum(Allapot, name="allapot", create_type=False))
    uj_allapot: Mapped[Allapot] = mapped_column(Enum(Allapot, name="allapot", create_type=False))
    megjegyzes: Mapped[str | None] = mapped_column(Text)
    felhasznalo = relationship("Felhasznalo", lazy="joined")
