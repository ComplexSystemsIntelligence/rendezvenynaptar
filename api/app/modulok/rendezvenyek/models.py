"""Rendezvény és felelősei (REQ-001, REQ-004). A felelősök külön táblában: a nyilvános
lekérdezés ezt a táblát nem olvassa, így személyes adat szerkezetileg nem kerülhet ki (NFR-03)."""

import enum
from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, Enum, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Alap, letrehozva_oszlop
from app.modulok.jogosultsag.models import Egyseg


class Allapot(enum.StrEnum):
    piszkozat = "piszkozat"
    bekuldott = "bekuldott"
    jovahagyott = "jovahagyott"
    visszakuldott = "visszakuldott"
    lemondott = "lemondott"


class Lathatosag(enum.StrEnum):
    nyilvanos = "nyilvanos"
    egyetemi = "egyetemi"
    egysegen_beluli = "egysegen_beluli"


class RendezvenyTipus(Alap):
    """Karbantartott típuslista (REQ-006); a tartalmát a K-10 dönti el, nem a kód."""

    __tablename__ = "rendezveny_tipus"
    id: Mapped[int] = mapped_column(primary_key=True)
    nev: Mapped[str] = mapped_column(String(100), unique=True)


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
    # REQ-006: az API kötelezően kéri; az adatbázisban üres is lehet a típuslista előtti rendezvényeknél
    tipus_id: Mapped[int | None] = mapped_column(ForeignKey("rendezveny_tipus.id"), index=True)
    kiemelt: Mapped[bool] = mapped_column(Boolean, default=False)
    megjegyzes: Mapped[str | None] = mapped_column(Text)
    allapot: Mapped[Allapot] = mapped_column(Enum(Allapot, name="allapot"), default=Allapot.piszkozat)
    letrehozo_id: Mapped[int] = mapped_column(ForeignKey("felhasznalo.id"))
    letrehozva: Mapped[datetime] = letrehozva_oszlop()
    jovahagyo_id: Mapped[int | None] = mapped_column(ForeignKey("felhasznalo.id"))
    jovahagyva: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    visszakuldes_indoklasa: Mapped[str | None] = mapped_column(Text)

    egyseg: Mapped[Egyseg] = relationship(lazy="joined")
    tipus: Mapped[RendezvenyTipus | None] = relationship(lazy="joined")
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
    jovahagyo = relationship("Felhasznalo", foreign_keys=[jovahagyo_id], lazy="joined")
    letrehozo = relationship("Felhasznalo", foreign_keys=[letrehozo_id], lazy="joined")


class Felelos(Alap):
    __tablename__ = "felelos"
    id: Mapped[int] = mapped_column(primary_key=True)
    rendezveny_id: Mapped[int] = mapped_column(ForeignKey("rendezveny.id", ondelete="CASCADE"), index=True)
    nev: Mapped[str] = mapped_column(String(200))
    email: Mapped[str] = mapped_column(String(320))
