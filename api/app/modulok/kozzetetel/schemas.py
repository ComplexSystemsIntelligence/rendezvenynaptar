from app.modulok.jogosultsag.schemas import EgysegKi
from app.sema import KimenoIdopont, Sema


class TipusKi(Sema):
    id: int
    nev: str


class NyilvanosRendezveny(Sema):
    """Nyilvános nézet: felelős, megjegyzés, igény – semmi személyes adat (NFR-03)."""

    id: int
    cim: str
    leiras: str | None
    kezdes: KimenoIdopont
    befejezes: KimenoIdopont
    helyszin: str
    egyseg: EgysegKi
    tipus: TipusKi | None
    elmarad: bool
