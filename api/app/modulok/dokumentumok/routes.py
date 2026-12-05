"""Háttérdokumentum-végpontok (REQ-207). Csak bejelentkezve; a letöltés mindig mellékletként."""

from typing import Annotated
from urllib.parse import quote

from fastapi import APIRouter, Depends, Response, UploadFile, status

from app.azonositas import Bejelentkezett
from app.db import DB
from app.modulok.dokumentumok import service
from app.modulok.dokumentumok.tar import Tar, tar
from app.modulok.rendezvenyek.schemas import Dokumentum

router = APIRouter(prefix="/api", tags=["dokumentumok"])
T = Annotated[Tar, Depends(tar)]


@router.post(
    "/rendezvenyek/{rendezvenyId}/dokumentumok",
    response_model=Dokumentum,
    status_code=status.HTTP_201_CREATED,
    operation_id="dokumentumFeltoltes",
)
async def dokumentum_feltoltes(rendezvenyId: int, fajl: UploadFile, f: Bejelentkezett, s: DB, t: T):  # noqa: N803
    tartalom = await fajl.read(service.LEGNAGYOBB + 1)  # a korlátnál többet be sem olvasunk
    d = service.feltolt(s, t, f, rendezvenyId, fajl.filename or "dokumentum", tartalom)
    return {
        "id": d.id,
        "fajlnev": d.fajlnev,
        "meret": d.meret,
        "tipus": d.tipus,
        "feltoltve": d.feltoltve,
        "feltoltotte": f.nev,
    }


@router.get(
    "/dokumentumok/{dokumentumId}",
    operation_id="dokumentumLetoltes",
    response_class=Response,
    responses={200: {"content": {"*/*": {}}, "description": "a dokumentum, eredeti típusával"}},
)
def dokumentum_letoltes(dokumentumId: int, f: Bejelentkezett, s: DB, t: T):  # noqa: N803
    d, tartalom = service.letolt(s, t, f, dokumentumId)
    return Response(
        tartalom,
        media_type=d.tipus,
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{quote(d.fajlnev)}",
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, no-store",
        },
    )


@router.delete(
    "/dokumentumok/{dokumentumId}", status_code=status.HTTP_204_NO_CONTENT, operation_id="dokumentumTorles"
)
def dokumentum_torles(dokumentumId: int, f: Bejelentkezett, s: DB, t: T):  # noqa: N803
    service.torol(s, t, f, dokumentumId)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
