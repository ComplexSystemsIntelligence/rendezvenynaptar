"""Háttérdokumentumok (REQ-207): metaadat az adatbázisban, tartalom a fájltárban."""

from datetime import datetime

from sqlalchemy import BigInteger, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Alap, letrehozva_oszlop


class Dokumentum(Alap):
    __tablename__ = "dokumentum"
    id: Mapped[int] = mapped_column(primary_key=True)
    rendezveny_id: Mapped[int] = mapped_column(ForeignKey("rendezveny.id", ondelete="CASCADE"), index=True)
    fajlnev: Mapped[str] = mapped_column(String(255))  # az eredeti név, csak megjelenítésre
    tipus: Mapped[str] = mapped_column(String(100))  # ellenőrzött MIME-típus
    meret: Mapped[int] = mapped_column(BigInteger)
    tarolo_kulcs: Mapped[str] = mapped_column(String(100), unique=True)  # véletlen név a tárban
    feltolto_id: Mapped[int] = mapped_column(ForeignKey("felhasznalo.id"))
    feltoltve: Mapped[datetime] = letrehozva_oszlop()
    feltolto = relationship("Felhasznalo", lazy="joined")
