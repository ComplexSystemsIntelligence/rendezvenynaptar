from pydantic import Field

from app.modulok.rendezvenyek.models import Allapot
from app.sema import KimenoIdopont, Sema, elhagyhato


class NaploBejegyzesKi(Sema):
    idopont: KimenoIdopont
    felhasznalo: str
    regi_allapot: Allapot
    uj_allapot: Allapot
    mezok: list[str] | None = elhagyhato()  # REQ-202: módosított mezők
    megjegyzes: str | None = Field(default=None, exclude_if=lambda v: v is None)


class Indoklas(Sema):
    indoklas: str = Field(min_length=3, max_length=2000)
