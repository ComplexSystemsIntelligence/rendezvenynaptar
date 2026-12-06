"""Azonosítás: munkamenet-süti (ADR-0003).

Az OpenID Connect-bejelentkezés a 11. modulban készül; addig a fejlesztői mód
(`AUTH_MODE=fejlesztoi`) egy rejtett végponttal ad munkamenetet a tesztfelhasználóknak.
Élesben ez a mód nem indítható (config.Beallitasok.ellenoriz).
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from sqlalchemy import select

from app.config import beallitasok
from app.db import DB
from app.hibak import Problema
from app.modulok.jogosultsag.models import Felhasznalo

SUTI = "rn_session"


def _alairo() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(beallitasok().secret_key, salt="rn-munkamenet")


def munkamenet_suti(felhasznalo_id: int) -> str:
    return _alairo().dumps({"f": felhasznalo_id})


def _felhasznalo_id(suti: str | None) -> int | None:
    if not suti:
        return None
    try:
        adat = _alairo().loads(suti, max_age=beallitasok().munkamenet_perc * 60)
    except (BadSignature, SignatureExpired):
        return None
    return adat.get("f")


def opcionalis_felhasznalo(request: Request, s: DB) -> Felhasznalo | None:
    fid = _felhasznalo_id(request.cookies.get(SUTI))
    return s.get(Felhasznalo, fid) if fid else None


def bejelentkezett(f: Annotated[Felhasznalo | None, Depends(opcionalis_felhasznalo)]) -> Felhasznalo:
    if f is None:
        raise Problema(401, "Ehhez a művelethez be kell jelentkezni.")
    return f


Bejelentkezett = Annotated[Felhasznalo, Depends(bejelentkezett)]
Latogato = Annotated[Felhasznalo | None, Depends(opcionalis_felhasznalo)]

fejlesztoi_router = APIRouter(include_in_schema=False)


@fejlesztoi_router.get("/api/fejlesztoi/bejelentkezes")
def fejlesztoi_bejelentkezes(email: str, response: Response, s: DB):
    """Csak AUTH_MODE=fejlesztoi mellett regisztrált végpont; nem része a szerződésnek."""
    f = s.scalar(select(Felhasznalo).where(Felhasznalo.email == email))
    if f is None:
        raise Problema(404, "Nincs ilyen tesztfelhasználó.")
    response.set_cookie(SUTI, munkamenet_suti(f.id), httponly=True, samesite="lax")
    return {"bejelentkezve": f.email}
