"""Push-feliratkozások és a kimenő push-értesítések sora (SPEC 005, REQ-404…407)."""

from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Alap, letrehozva_oszlop


class PushFeliratkozas(Alap):
    """Egy eszköz (Expo push token) követ egy közzétett rendezvényt. Név, e-mail nincs (NFR-03)."""

    __tablename__ = "push_feliratkozas"
    __table_args__ = (UniqueConstraint("token", "rendezveny_id", name="uq_push_feliratkozas_token"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    token: Mapped[str] = mapped_column(String(200), index=True)
    rendezveny_id: Mapped[int] = mapped_column(ForeignKey("rendezveny.id", ondelete="CASCADE"), index=True)
    letrehozva: Mapped[datetime] = letrehozva_oszlop()


class KimenoPush(Alap):
    """Kimenő push-értesítés (ADR-0005 mintájára: a változás tranzakciójában kerül a sorba)."""

    __tablename__ = "kimeno_push"
    __table_args__ = (Index("ix_kimeno_push_fuggo", "elkuldve", "kovetkezo_probalkozas"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    token: Mapped[str] = mapped_column(String(200))
    cim: Mapped[str] = mapped_column(String(200))
    szoveg: Mapped[str] = mapped_column(String(500))
    adat: Mapped[dict] = mapped_column(JSON, default=dict)
    letrehozva: Mapped[datetime] = letrehozva_oszlop()
    kovetkezo_probalkozas: Mapped[datetime] = letrehozva_oszlop()
    probalkozas: Mapped[int] = mapped_column(Integer, default=0)
    elkuldve: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    jegy: Mapped[str | None] = mapped_column(String(100))  # az Expo jegyazonosítója (ticket id)
    nyugtazva: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )  # a nyugta (receipt) ellenőrizve
    hiba: Mapped[str | None] = mapped_column(String(100))
