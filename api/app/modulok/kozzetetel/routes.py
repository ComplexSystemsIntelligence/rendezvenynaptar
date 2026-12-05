from fastapi import APIRouter, Response
from pydantic import AwareDatetime

from app.db import DB
from app.modulok.kozzetetel import ical, service
from app.modulok.kozzetetel.schemas import NyilvanosRendezveny

router = APIRouter(prefix="/api/public", tags=["nyilvános"])


@router.get("/events", response_model=list[NyilvanosRendezveny], operation_id="nyilvanosRendezvenyek")
def nyilvanos_rendezvenyek(
    s: DB, tol: AwareDatetime | None = None, ig: AwareDatetime | None = None, egyseg: int | None = None
) -> list[NyilvanosRendezveny]:
    """Bejelentkezés nélkül elérhető, csak olvasható (NFR-04). A sebességkorlátozás a 10. modulban."""
    return service.nyilvanos(s, tol, ig, egyseg)


@router.get(
    "/events.ics",
    operation_id="nyilvanosNaptarIcal",
    response_class=Response,
    responses={200: {"content": {"text/calendar": {}}, "description": "iCalendar (RFC 5545)"}},
)
def nyilvanos_ical(s: DB, egyseg: int | None = None) -> Response:
    """SPEC 002, REQ-101…103: előfizethető naptár (iCalendar), a nyilvános lista adataival."""
    return Response(
        ical.naptar(service.nyilvanos(s, None, None, egyseg), "rendezvenynaptar.uni-pannon.hu"),
        media_type="text/calendar; charset=utf-8",
        headers={
            "Content-Disposition": 'inline; filename="rendezvenyek.ics"',
            "Cache-Control": "public, max-age=900",
        },
    )
