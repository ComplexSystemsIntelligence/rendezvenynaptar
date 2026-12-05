"""Szerepkörök kiosztása és visszavonása az egységgazda által (REQ-051)."""

from fastapi import APIRouter, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.azonositas import Bejelentkezett
from app.db import DB
from app.hibak import Problema
from app.modulok.jogosultsag.models import Egyseg, Felhasznalo, Szerep, Szerepkor
from app.modulok.jogosultsag.schemas import SzerepkorKi, SzerepkorKiosztas
from app.modulok.jogosultsag.service import megkovetel

router = APIRouter(prefix="/api/egysegek/{egysegId}/szerepkorok", tags=["jogosultság"])


def _egysegazda(s: Session, f: Felhasznalo, egyseg_id: int) -> None:
    if s.get(Egyseg, egyseg_id) is None:
        raise Problema(404, "Nincs ilyen szervezeti egység.")
    megkovetel(f, egyseg_id, Szerep.egysegazda)


def kioszt(s: Session, f: Felhasznalo, egyseg_id: int, a: SzerepkorKiosztas) -> Szerepkor:
    _egysegazda(s, f, egyseg_id)
    email = str(a.felhasznalo_email).lower()
    cel = s.scalar(select(Felhasznalo).where(Felhasznalo.email == email))
    if cel is None:
        # Előzetes felvétel: az első egyetemi bejelentkezéskor az e-mail-cím köti össze (ADR-0003)
        cel = Felhasznalo(nev=email, email=email)
        s.add(cel)
        s.flush()
    sz = s.scalar(select(Szerepkor).filter_by(felhasznalo_id=cel.id, egyseg_id=egyseg_id, szerep=a.szerep))
    if sz is None:  # idempotens: a már meglévő szerepkört adja vissza
        sz = Szerepkor(felhasznalo_id=cel.id, egyseg_id=egyseg_id, szerep=a.szerep)
        s.add(sz)
        s.flush()
    return sz


def visszavon(s: Session, f: Felhasznalo, egyseg_id: int, szerepkor_id: int) -> None:
    _egysegazda(s, f, egyseg_id)
    sz = s.get(Szerepkor, szerepkor_id)
    if sz is None or sz.egyseg_id != egyseg_id:
        raise Problema(404, "Nincs ilyen szerepkör ebben az egységben.")
    if sz.felhasznalo_id == f.id and sz.szerep == Szerep.egysegazda:
        raise Problema(409, "A saját egységgazdai szerepkörödet nem vonhatod vissza.")
    s.delete(sz)
    s.flush()


@router.post(
    "", response_model=SzerepkorKi, status_code=status.HTTP_201_CREATED, operation_id="szerepkorKiosztas"
)
def szerepkor_kiosztas(egysegId: int, adat: SzerepkorKiosztas, f: Bejelentkezett, s: DB):  # noqa: N803
    return kioszt(s, f, egysegId, adat)


@router.delete("/{szerepkorId}", status_code=status.HTTP_204_NO_CONTENT, operation_id="szerepkorVisszavonas")
def szerepkor_visszavonas(egysegId: int, szerepkorId: int, f: Bejelentkezett, s: DB):  # noqa: N803
    visszavon(s, f, egysegId, szerepkorId)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
