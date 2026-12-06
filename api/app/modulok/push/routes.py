from fastapi import APIRouter, Response

from app.db import DB
from app.modulok.push import service
from app.modulok.push.schemas import PushFeliratkozasBe

router = APIRouter(prefix="/api/public", tags=["nyilvános"])


@router.post("/push-feliratkozasok", status_code=204, operation_id="pushFeliratkozas")
def feliratkozas(s: DB, adatok: PushFeliratkozasBe) -> Response:
    """REQ-404: egy eszköz követ egy nyilvános rendezvényt (bejelentkezés nélkül, sebességkorláttal)."""
    service.feliratkozik(s, adatok.token, adatok.rendezveny_id)
    return Response(status_code=204)


@router.post("/push-leiratkozasok", status_code=204, operation_id="pushLeiratkozas")
def leiratkozas(s: DB, adatok: PushFeliratkozasBe) -> Response:
    """REQ-405: a követés megszüntetése. A token nem kerül az URL-be (napló, proxy)."""
    service.leiratkozik(s, adatok.token, adatok.rendezveny_id)
    return Response(status_code=204)
