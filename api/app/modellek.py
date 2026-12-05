"""Minden modell egy helyen – az Alembic és a tesztek innen látják a teljes sémát."""

from app.db import Alap
from app.modulok.ertesites.models import Emlekezteto, KimenoErtesites
from app.modulok.igenyek.models import Mediaigeny, MediaigenyAllapot, SzervezesiIgeny
from app.modulok.jogosultsag.models import Egyseg, Felhasznalo, Szerep, Szerepkor
from app.modulok.jovahagyas.models import NaploBejegyzes
from app.modulok.rendezvenyek.models import Allapot, Felelos, Lathatosag, Rendezveny, RendezvenyTipus

__all__ = [
    "Alap",
    "Allapot",
    "Egyseg",
    "Emlekezteto",
    "KimenoErtesites",
    "Felelos",
    "Felhasznalo",
    "Lathatosag",
    "Mediaigeny",
    "MediaigenyAllapot",
    "SzervezesiIgeny",
    "NaploBejegyzes",
    "Rendezveny",
    "RendezvenyTipus",
    "Szerep",
    "Szerepkor",
]
