from typing import Annotated

from pydantic import Field

from app.modulok.rendezvenyek.models import Allapot
from app.sema import KimenoIdopont, Sema


class Indoklas(Sema):
    indoklas: Annotated[str, Field(min_length=3, max_length=2000)]


class NaploBejegyzesKi(Sema):
    idopont: KimenoIdopont
    felhasznalo: str
    regi_allapot: Allapot
    uj_allapot: Allapot
    megjegyzes: str | None
