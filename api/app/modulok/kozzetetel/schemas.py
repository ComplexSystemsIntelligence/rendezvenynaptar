from app.modulok.jogosultsag.schemas import EgysegKi
from app.sema import KimenoIdopont, Sema


class CimkeKi(Sema):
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
    temak: list[CimkeKi]
    campusok: list[CimkeKi]
    elmarad: bool
