from datetime import date
from typing import Annotated

from pydantic import Field

from app.modulok.igenyek.models import IgenyTipus, MediaigenyAllapot, MediaTipus
from app.sema import Sema, elhagyhato


class SzervezesiIgenyAdatok(Sema):
    tipus: IgenyTipus
    leiras: Annotated[str, Field(min_length=1, max_length=1000)]
    felelos_nev: Annotated[str, Field(min_length=1, max_length=200)]
    hatarido: date


class SzervezesiIgeny(SzervezesiIgenyAdatok):
    id: int


class MediaigenyAdatok(Sema):
    tipus: MediaTipus
    leiras: Annotated[str, Field(max_length=1000)] | None = None
    hatarido: date


class Mediaigeny(MediaigenyAdatok):
    leiras: str | None = elhagyhato()
    id: int
    rendezveny_id: int
    allapot: MediaigenyAllapot
    indoklas: str | None = None
