from typing import Annotated

from fastapi import APIRouter, Query, Response
from pydantic import AwareDatetime

from app.db import DB
from app.modulok.kozzetetel import ical, service
from app.modulok.kozzetetel.schemas import CimkeKi, NyilvanosRendezveny
from app.modulok.rendezvenyek import service as rendezvenyek

Lista = Annotated[list[int] | None, Query()]

router = APIRouter(prefix="/api/public", tags=["nyilvános"])


@router.get("/events", response_model=list[NyilvanosRendezveny], operation_id="nyilvanosRendezvenyek")
def nyilvanos_rendezvenyek(
    s: DB,
    tol: AwareDatetime | None = None,
    ig: AwareDatetime | None = None,
    egyseg: int | None = None,
    tema: Lista = None,
    campus: Lista = None,
) -> list[NyilvanosRendezveny]:
    """Bejelentkezés nélkül, csak olvasható, korlátozott (NFR-04); szűrés: egység, téma, campus (REQ-206)."""
    return service.nyilvanos(s, tol, ig, egyseg, tema, campus)


@router.get("/temak", response_model=list[CimkeKi], operation_id="temak")
def temak(s: DB):
    """REQ-204: a témák listája – a szűrőkhöz, az űrlaphoz és a beágyazott naptárhoz."""
    return rendezvenyek.temak(s)


@router.get("/campusok", response_model=list[CimkeKi], operation_id="campusok")
def campusok(s: DB):
    """REQ-205: a campusok listája."""
    return rendezvenyek.campusok(s)


@router.get(
    "/events.ics",
    operation_id="nyilvanosNaptarIcal",
    response_class=Response,
    responses={200: {"content": {"text/calendar": {}}, "description": "iCalendar (RFC 5545)"}},
)
def nyilvanos_ical(s: DB, egyseg: int | None = None, tema: Lista = None, campus: Lista = None) -> Response:
    """SPEC 002, REQ-101…103: előfizethető naptár (iCalendar), a nyilvános lista adataival."""
    return Response(
        ical.naptar(service.nyilvanos(s, None, None, egyseg, tema, campus), "rendezvenynaptar.uni-pannon.hu"),
        media_type="text/calendar; charset=utf-8",
        headers={
            "Content-Disposition": 'inline; filename="rendezvenyek.ics"',
            "Cache-Control": "public, max-age=900",
        },
    )
