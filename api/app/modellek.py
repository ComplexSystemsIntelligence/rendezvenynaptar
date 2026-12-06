"""Minden modell egy helyen – az Alembic és a tesztek innen látják a teljes sémát."""

from app.db import Alap
from app.modulok.dokumentumok.models import Dokumentum
from app.modulok.ertesites.models import KimenoErtesites, TeendoEmlekezteto
from app.modulok.igenyek.models import Mediaigeny, MediaigenyAllapot, SzervezesiIgeny
from app.modulok.jogosultsag.models import Egyseg, Felhasznalo, Szerep, Szerepkor
from app.modulok.munkafolyamat.models import NaploBejegyzes
from app.modulok.push.models import KimenoPush, PushFeliratkozas
from app.modulok.rendezvenyek.models import Allapot, Campus, Felelos, Lathatosag, Rendezveny, Tema

__all__ = [
    "Alap",
    "Allapot",
    "Egyseg",
    "TeendoEmlekezteto",
    "KimenoErtesites",
    "Felelos",
    "Felhasznalo",
    "Lathatosag",
    "Mediaigeny",
    "MediaigenyAllapot",
    "SzervezesiIgeny",
    "NaploBejegyzes",
    "Rendezveny",
    "Tema",
    "Campus",
    "Dokumentum",
    "KimenoPush",
    "PushFeliratkozas",
    "Szerep",
    "Szerepkor",
]
