"""Rendezvény-végpontok. Az útvonal csak fogad és válaszol; a szabályok a service-ben vannak."""

from fastapi import APIRouter, status

from app.azonositas import Bejelentkezett
from app.db import DB
from app.modulok.rendezvenyek import service
from app.modulok.rendezvenyek.kimenet import rendezveny_ki
from app.modulok.rendezvenyek.models import Allapot
from app.modulok.rendezvenyek.schemas import Rendezveny, RendezvenyAdatok, RendezvenyModositas

router = APIRouter(prefix="/api/rendezvenyek", tags=["rendezvények"])


@router.get("", response_model=list[Rendezveny], operation_id="rendezvenyekListaja")
def rendezvenyek_listaja(f: Bejelentkezett, s: DB, allapot: Allapot | None = None, egyseg: int | None = None):
    return [rendezveny_ki(s, r) for r in service.lista(s, f, allapot, egyseg)]


@router.post(
    "", response_model=Rendezveny, status_code=status.HTTP_201_CREATED, operation_id="rendezvenyLetrehozas"
)
def rendezveny_letrehozas(adatok: RendezvenyAdatok, f: Bejelentkezett, s: DB):
    return rendezveny_ki(s, service.letrehoz(s, f, adatok))


@router.get("/{rendezvenyId}", response_model=Rendezveny, operation_id="rendezveny")
def rendezveny(rendezvenyId: int, f: Bejelentkezett, s: DB):  # noqa: N803 – a szerződés paraméterneve
    return rendezveny_ki(s, service.lekerdez(s, f, rendezvenyId))


@router.patch("/{rendezvenyId}", response_model=Rendezveny, operation_id="rendezvenyModositas")
def rendezveny_modositas(rendezvenyId: int, adatok: RendezvenyModositas, f: Bejelentkezett, s: DB):  # noqa: N803
    return rendezveny_ki(s, service.modosit(s, f, rendezvenyId, adatok))
