from pydantic import EmailStr

from app.modulok.jogosultsag.models import Szerep
from app.sema import Sema


class EgysegKi(Sema):
    id: int
    nev: str
    kar: str | None = None


class SzerepkorKi(Sema):
    id: int
    egyseg_id: int
    szerep: Szerep


class FelhasznaloKi(Sema):
    id: int
    nev: str
    email: EmailStr
    szerepkorok: list[SzerepkorKi]


class SzerepkorKiosztas(Sema):
    felhasznalo_email: EmailStr
    szerep: Szerep
