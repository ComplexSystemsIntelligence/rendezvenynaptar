"""Egységek, felhasználók és szerepkörök (REQ-050, REQ-051, ADR-0003)."""

import enum
from datetime import datetime

from sqlalchemy import Enum, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Alap, letrehozva_oszlop


class Szerep(enum.StrEnum):
    """A jóváhagyó szerepkör az ADR-0006-tal megszűnt; a szervező szerepkör az egységtagságot jelöli,
    a szerkesztésnek nem feltétele (REQ-201, REQ-202)."""

    szervezo = "szervezo"
    kommunikacio = "kommunikacio"
    egysegazda = "egysegazda"


class Egyseg(Alap):
    __tablename__ = "egyseg"
    id: Mapped[int] = mapped_column(primary_key=True)
    nev: Mapped[str] = mapped_column(String(200), unique=True)
    kar: Mapped[str | None] = mapped_column(String(200))  # az ütközésfigyeléshez (REQ-005)


class Felhasznalo(Alap):
    __tablename__ = "felhasznalo"
    id: Mapped[int] = mapped_column(primary_key=True)
    nev: Mapped[str] = mapped_column(String(200))
    email: Mapped[str] = mapped_column(String(320), unique=True)
    letrehozva: Mapped[datetime] = letrehozva_oszlop()
    szerepkorok: Mapped[list["Szerepkor"]] = relationship(
        back_populates="felhasznalo", cascade="all, delete-orphan", lazy="selectin"
    )

    def szerepei(self, egyseg_id: int) -> set[Szerep]:
        return {sz.szerep for sz in self.szerepkorok if sz.egyseg_id == egyseg_id}

    def van_szerepe(self, szerep: Szerep, egyseg_id: int | None = None) -> bool:
        return any(
            sz.szerep == szerep and (egyseg_id is None or sz.egyseg_id == egyseg_id)
            for sz in self.szerepkorok
        )

    def egysegei(self) -> set[int]:
        return {sz.egyseg_id for sz in self.szerepkorok}


class Szerepkor(Alap):
    """Felhasználó × szervezeti egység × szerep (REQ-051)."""

    __tablename__ = "szerepkor"
    __table_args__ = (UniqueConstraint("felhasznalo_id", "egyseg_id", "szerep", name="uq_szerepkor_harmas"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    felhasznalo_id: Mapped[int] = mapped_column(ForeignKey("felhasznalo.id", ondelete="CASCADE"))
    egyseg_id: Mapped[int] = mapped_column(ForeignKey("egyseg.id", ondelete="CASCADE"))
    szerep: Mapped[Szerep] = mapped_column(Enum(Szerep, name="szerep"))
    felhasznalo: Mapped[Felhasznalo] = relationship(back_populates="szerepkorok")
