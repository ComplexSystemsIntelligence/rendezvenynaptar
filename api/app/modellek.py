"""Minden modell egy helyen – az Alembic és a tesztek innen látják a teljes sémát."""

from app.db import Alap
from app.modulok.jogosultsag.models import Egyseg, Felhasznalo, Szerep, Szerepkor

__all__ = ["Alap", "Egyseg", "Felhasznalo", "Szerep", "Szerepkor"]
