"""Napló: ki, mikor, miből mibe (NFR-05) – és mely mezőket módosította (REQ-202, ADR-0006)."""

from datetime import datetime

from sqlalchemy import ARRAY, Enum, ForeignKey, String, Text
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
    # REQ-202: mezőmódosításnál a módosított mezők neve (az állapot ilyenkor nem változik)
    mezok: Mapped[list[str] | None] = mapped_column(ARRAY(String(50)))
    megjegyzes: Mapped[str | None] = mapped_column(Text)
    felhasznalo = relationship("Felhasznalo", lazy="joined")
