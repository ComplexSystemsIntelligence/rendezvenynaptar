"""Jogosultsági végpontok: /api/me, /api/egysegek (REQ-050)."""

from fastapi import APIRouter
from sqlalchemy import select

from app.azonositas import Bejelentkezett
from app.db import DB
from app.modulok.jogosultsag.models import Egyseg
from app.modulok.jogosultsag.schemas import EgysegKi, FelhasznaloKi

router = APIRouter(prefix="/api", tags=["jogosultság"])


@router.get("/me", response_model=FelhasznaloKi, operation_id="sajatAdatok")
def sajat_adatok(f: Bejelentkezett):
    return f


@router.get("/egysegek", response_model=list[EgysegKi], operation_id="egysegek")
def egysegek(_: Bejelentkezett, s: DB):
    return s.scalars(select(Egyseg).order_by(Egyseg.nev)).all()
