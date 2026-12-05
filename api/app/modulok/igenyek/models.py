"""Szervezési és médiaigények (REQ-010, REQ-011, REQ-030, REQ-031)."""

import enum
from datetime import date

from sqlalchemy import Date, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Alap


class IgenyTipus(enum.StrEnum):
    helyszin = "helyszin"
    technika = "technika"
    ellatas = "ellatas"
    egyeb = "egyeb"


class MediaTipus(enum.StrEnum):
    foto = "foto"
    video = "video"
    sajtokozlemeny = "sajtokozlemeny"
    kozossegi_media = "kozossegi_media"


class MediaigenyAllapot(enum.StrEnum):
    varakozik = "varakozik"
    befogadva = "befogadva"
    elutasitva = "elutasitva"
    lezarva = "lezarva"


class SzervezesiIgeny(Alap):
    __tablename__ = "szervezesi_igeny"
    id: Mapped[int] = mapped_column(primary_key=True)
    rendezveny_id: Mapped[int] = mapped_column(ForeignKey("rendezveny.id", ondelete="CASCADE"), index=True)
    tipus: Mapped[IgenyTipus] = mapped_column(Enum(IgenyTipus, name="igeny_tipus"))
    leiras: Mapped[str] = mapped_column(Text)
    felelos_nev: Mapped[str] = mapped_column(String(200))  # személyes adat: nyilvánosan nem jelenik meg
    hatarido: Mapped[date] = mapped_column(Date)


class Mediaigeny(Alap):
    __tablename__ = "mediaigeny"
    id: Mapped[int] = mapped_column(primary_key=True)
    rendezveny_id: Mapped[int] = mapped_column(ForeignKey("rendezveny.id", ondelete="CASCADE"), index=True)
    tipus: Mapped[MediaTipus] = mapped_column(Enum(MediaTipus, name="media_tipus"))
    leiras: Mapped[str | None] = mapped_column(Text)
    hatarido: Mapped[date] = mapped_column(Date)
    allapot: Mapped[MediaigenyAllapot] = mapped_column(
        Enum(MediaigenyAllapot, name="mediaigeny_allapot"), default=MediaigenyAllapot.varakozik
    )
    indoklas: Mapped[str | None] = mapped_column(Text)
    rendezveny = relationship("Rendezveny", back_populates="mediaigenyek")
