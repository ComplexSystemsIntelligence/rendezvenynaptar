"""Metrikák Prometheus-formátumban (15. modul, SPEC 004).

A négy „aranyjel” közül a kérésekre a latenciát, a forgalmat és a hibát mérjük (`rn_keresek_*`); a
telítettséget itt a kimenő értesítések sora jelzi: ha a sor nő, vagy a legrégebbi függő értesítés egyre
öregebb, a küldés akadozik (`rn_kimeno_*`). A sor adatait a lekérdezés pillanatában olvassuk az
adatbázisból, így a metrika a munkás folyamattól függetlenül is igaz.

A végpont (`GET /api/metrics`) csak a `METRIKA_TOKEN` birtokában olvasható; token nélkül nem létezik.
"""

import hmac
from datetime import UTC, datetime

from fastapi import APIRouter, Header, HTTPException, Response
from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, Counter, Histogram, generate_latest
from prometheus_client.core import GaugeMetricFamily
from sqlalchemy import func, select
from sqlalchemy.orm import Session

REGISZTER = CollectorRegistry()
# A metrikavégpontot és az állapot-ellenőrzéseket nem naplózzuk soronként: percenként többször hívják
NEM_NAPLOZOTT = {"/api/metrics", "/api/health", "/api/ready"}

KERESEK = Counter(
    "rn_keresek",
    "HTTP-kérések száma módszer, útvonalminta és állapotosztály szerint",
    ["modszer", "utvonal", "osztaly"],
    registry=REGISZTER,
)
LATENCIA = Histogram(
    "rn_keres_ido_masodperc",
    "A kérések kiszolgálási ideje (másodperc)",
    ["utvonal"],
    # NFR-01: a nyilvános havi nézet 95. percentilise 500 ms alatt – a 0,5-ös határ legyen vödörhatár
    buckets=(0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
    registry=REGISZTER,
)


def allapot_osztaly(allapot: int) -> str:
    return f"{allapot // 100}xx"


def keres_megfigyel(modszer: str, utvonal: str, allapot: int, ido: float) -> None:
    KERESEK.labels(modszer, utvonal, allapot_osztaly(allapot)).inc()
    if utvonal not in NEM_NAPLOZOTT:
        LATENCIA.labels(utvonal).observe(ido)


def kimeno_sor_allapota(s: Session, most: datetime | None = None) -> tuple[int, float, int]:
    """(függő értesítések száma, a legrégebbi függő kora másodpercben, végleg sikertelenek száma)."""
    from app.modulok.ertesites.models import KimenoErtesites
    from app.munkas import LEGTOBB_PROBALKOZAS

    most = most or datetime.now(UTC)
    fuggo = KimenoErtesites.elkuldve.is_(None) & (KimenoErtesites.probalkozas < LEGTOBB_PROBALKOZAS)
    darab, legregebbi = s.execute(
        select(func.count(), func.min(KimenoErtesites.letrehozva)).where(fuggo)
    ).one()
    sikertelen = s.scalar(
        select(func.count()).where(
            KimenoErtesites.elkuldve.is_(None), KimenoErtesites.probalkozas >= LEGTOBB_PROBALKOZAS
        )
    )
    kor = (most - legregebbi).total_seconds() if legregebbi else 0.0
    return darab, max(kor, 0.0), sikertelen or 0


class KimenoSorGyujto:
    """Lekérdezéskor olvasott mérőszámok a kimenő sorról (telítettség)."""

    def collect(self):
        from app import db

        db.motor()
        with Session(db.motor()) as s:
            darab, kor, sikertelen = kimeno_sor_allapota(s)
        yield GaugeMetricFamily("rn_kimeno_fuggo", "Elküldésre váró értesítések száma", value=darab)
        yield GaugeMetricFamily(
            "rn_kimeno_legregebbi_masodperc", "A legrégebbi függő értesítés kora (másodperc)", value=kor
        )
        yield GaugeMetricFamily(
            "rn_kimeno_vegleg_sikertelen", "A próbálkozások után sem elküldött értesítések", value=sikertelen
        )


REGISZTER.register(KimenoSorGyujto())


def router(token: str | None) -> APIRouter:
    r = APIRouter()
    if not token:
        return r  # token nélkül a végpont nem létezik (404)

    @r.get("/api/metrics", include_in_schema=False)
    def metrikak(authorization: str = Header(default="")) -> Response:
        varhato = f"Bearer {token}"
        if not hmac.compare_digest(authorization.encode(), varhato.encode()):
            raise HTTPException(401, "érvényes metrikatoken szükséges")
        return Response(generate_latest(REGISZTER), media_type=CONTENT_TYPE_LATEST)

    return r
