"""Kimenő értesítések sora (outbox) és az elküldött teendő-emlékeztetők (REQ-027, REQ-090, REQ-211)."""

from datetime import date, datetime

from sqlalchemy import ARRAY, Date, DateTime, ForeignKey, Index, Integer, String, Text, UniqueConstraint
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


class TeendoEmlekezteto(Alap):
    """Melyik teendőről (szervezési igény) és melyik határidejéről ment már emlékeztető (REQ-211, K-11).

    Teendőnként és határidőnként legfeljebb egy; ha a határidő változik, az új határidőre újra megy.
    """

    __tablename__ = "teendo_emlekezteto"
    __table_args__ = (UniqueConstraint("igeny_id", "hatarido", name="uq_teendo_emlekezteto_hatarido"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    igeny_id: Mapped[int] = mapped_column(ForeignKey("szervezesi_igeny.id", ondelete="CASCADE"))
    hatarido: Mapped[date] = mapped_column(Date)
    kuldve: Mapped[datetime] = letrehozva_oszlop()
