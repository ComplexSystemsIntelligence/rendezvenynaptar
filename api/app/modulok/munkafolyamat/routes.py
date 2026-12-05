"""Munkafolyamat-végpontok: közzététel, visszavonás, lemondás, napló (ADR-0006)."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.azonositas import Bejelentkezett
from app.db import DB
from app.ertesites import Ertesito, ertesito
from app.modulok.munkafolyamat import service
from app.modulok.munkafolyamat.allapotgep import Muvelet
from app.modulok.munkafolyamat.schemas import NaploBejegyzesKi
from app.modulok.rendezvenyek.kimenet import rendezveny_ki
from app.modulok.rendezvenyek.schemas import Rendezveny

router = APIRouter(prefix="/api/rendezvenyek/{rendezvenyId}", tags=["rendezvények"])
Ert = Annotated[Ertesito, Depends(ertesito)]


def _muvelet_vegpont(muvelet: Muvelet):
    def vegpont(rendezvenyId: int, f: Bejelentkezett, s: DB, e: Ert):  # noqa: N803
        return rendezveny_ki(s, service.vegrehajt(s, f, rendezvenyId, muvelet, e))

    return vegpont


for _m in Muvelet:
    router.add_api_route(
        f"/{_m.value}",
        _muvelet_vegpont(_m),
        methods=["POST"],
        response_model=Rendezveny,
        operation_id=_m.value,
        name=_m.value,
    )


@router.get("/naplo", response_model=list[NaploBejegyzesKi], operation_id="allapotNaplo")
def allapot_naplo(rendezvenyId: int, f: Bejelentkezett, s: DB):  # noqa: N803
    return [
        NaploBejegyzesKi(
            idopont=n.idopont,
            felhasznalo=n.felhasznalo.nev,
            regi_allapot=n.regi_allapot,
            uj_allapot=n.uj_allapot,
            mezok=n.mezok,
            megjegyzes=n.megjegyzes,
        )
        for n in service.naplo(s, f, rendezvenyId)
    ]
