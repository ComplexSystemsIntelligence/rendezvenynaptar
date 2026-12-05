"""Kimenő értesítések sora (outbox) és az elküldött emlékeztetők (REQ-021, REQ-024, REQ-026, REQ-027)."""

from datetime import datetime

from sqlalchemy import ARRAY, DateTime, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Alap, letrehozva_oszlop


class KimenoErtesites(Alap):
    __tablename__ = "kimeno_ertesites"
    __table_args__ = (Index("ix_kimeno_fuggo", "elkuldve", "kovetkezo_probalkozas"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    cimzettek: Mapped[list[str]] = mapped_column(ARRAY(String(320)))
    targy: Mapped[str] = mapped_column(String(300))
    szoveg: Mapped[str] = mapped_column(Text)
    letrehozva: Mapped[datetime] = letrehozva_oszlop()
    kovetkezo_probalkozas: Mapped[datetime] = letrehozva_oszlop()
    probalkozas: Mapped[int] = mapped_column(Integer, default=0)
    elkuldve: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    hiba: Mapped[str | None] = mapped_column(Text)  # az utolsó hiba oka, címzett nélkül


class Emlekezteto(Alap):
    """Melyik beküldéshez ment már emlékeztető – egy beküldéshez legfeljebb egy (REQ-026)."""

    __tablename__ = "emlekezteto"
    __table_args__ = (UniqueConstraint("rendezveny_id", "bekuldve", name="uq_emlekezteto_bekuldes"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    rendezveny_id: Mapped[int] = mapped_column(ForeignKey("rendezveny.id", ondelete="CASCADE"))
    bekuldve: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    kuldve: Mapped[datetime] = letrehozva_oszlop()
