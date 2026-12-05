"""A rendezvények sémái – a docs/api/openapi.yaml RendezvenyAdatok, RendezvenyModositas és
Rendezveny sémájával egyeznek (a test_szerzodes.py ellenőrzi)."""

from typing import Annotated, Self

from pydantic import EmailStr, Field, model_validator

from app.modulok.igenyek.schemas import Mediaigeny, SzervezesiIgeny
from app.modulok.rendezvenyek.models import Allapot, Lathatosag
from app.sema import Idopont, KimenoIdopont, Sema, elhagyhato

Cim = Annotated[str, Field(min_length=1, max_length=200)]


class Cimke(Sema):
    """Téma vagy campus (REQ-204, REQ-205)."""

    id: int
    nev: str


class Dokumentum(Sema):
    """Háttérdokumentum metaadatai (REQ-207); a tartalom a /api/dokumentumok/{id} címről tölthető le."""

    id: int
    fajlnev: str
    meret: int
    tipus: str
    feltoltve: KimenoIdopont
    feltoltotte: str


class FelelosSema(Sema):
    nev: Annotated[str, Field(min_length=1, max_length=200)]
    email: EmailStr


class _IdopontEllenorzes:
    @model_validator(mode="after")
    def _befejezes_kesobbi(self) -> Self:
        # REQ-003, AC-003a: a befejezés nem lehet a kezdéssel azonos vagy korábbi
        kezdes, befejezes = getattr(self, "kezdes", None), getattr(self, "befejezes", None)
        if kezdes and befejezes and befejezes <= kezdes:
            raise ValueError("a befejezésnek később kell lennie a kezdésnél")
        return self


class RendezvenyAdatok(_IdopontEllenorzes, Sema):
    cim: Cim
    leiras: Annotated[str, Field(max_length=5000)] | None = None
    kezdes: Idopont
    befejezes: Idopont
    helyszin: Cim
    egyseg_id: int
    tema_idk: Annotated[list[int], Field(min_length=1)]  # REQ-204: legalább egy téma
    campus_idk: Annotated[list[int], Field(min_length=1)]  # REQ-205: legalább egy campus
    lathatosag: Lathatosag
    kiemelt: bool = False
    megjegyzes: Annotated[str, Field(max_length=2000)] | None = None
    felelosok: Annotated[list[FelelosSema], Field(min_length=1)]  # REQ-001: legalább egy felelős


class RendezvenyModositas(_IdopontEllenorzes, Sema):
    cim: Cim | None = None
    leiras: Annotated[str, Field(max_length=5000)] | None = None
    kezdes: Idopont | None = None
    befejezes: Idopont | None = None
    helyszin: Cim | None = None
    egyseg_id: int | None = None
    tema_idk: Annotated[list[int], Field(min_length=1)] | None = None
    campus_idk: Annotated[list[int], Field(min_length=1)] | None = None
    lathatosag: Lathatosag | None = None
    kiemelt: bool | None = None
    megjegyzes: Annotated[str, Field(max_length=2000)] | None = None
    felelosok: Annotated[list[FelelosSema], Field(min_length=1)] | None = None


class Rendezveny(Sema):
    id: int
    cim: str
    leiras: str | None = elhagyhato()
    kezdes: KimenoIdopont
    befejezes: KimenoIdopont
    helyszin: str
    egyseg_id: int
    temak: list[Cimke]
    campusok: list[Cimke]
    lathatosag: Lathatosag
    kiemelt: bool
    megjegyzes: str | None = elhagyhato()
    felelosok: list[FelelosSema]
    allapot: Allapot
    letrehozva: KimenoIdopont
    kozzetette: str | None
    kozzeteve: KimenoIdopont | None
    modositotta: str | None
    modositva: KimenoIdopont | None
    igenyek: list[SzervezesiIgeny]
    mediaigenyek: list[Mediaigeny]
    dokumentumok: list[Dokumentum]
    figyelmeztetesek: list[str]
