from fastapi import APIRouter
from pydantic import AwareDatetime

from app.db import DB
from app.modulok.kozzetetel import service
from app.modulok.kozzetetel.schemas import NyilvanosRendezveny

router = APIRouter(prefix="/api/public", tags=["nyilvános"])


@router.get("/events", response_model=list[NyilvanosRendezveny], operation_id="nyilvanosRendezvenyek")
def nyilvanos_rendezvenyek(
    s: DB, tol: AwareDatetime | None = None, ig: AwareDatetime | None = None, egyseg: int | None = None
) -> list[NyilvanosRendezveny]:
    """Bejelentkezés nélkül elérhető, csak olvasható (NFR-04). A sebességkorlátozás a 10. modulban."""
    return service.nyilvanos(s, tol, ig, egyseg)
