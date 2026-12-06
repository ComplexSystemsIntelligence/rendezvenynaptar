"""Strukturált naplózás és kérésazonosító (16. modul, SPEC 004).

Élesben minden naplósor egy JSON-objektum a szabványos kimeneten (12 faktoros alkalmazás: a napló
eseményfolyam, a gyűjtése a platform dolga). Minden kéréshez tartozik egy azonosító (`X-Request-ID`):
ha a hívó küld érvényeset, azt használjuk, különben újat képzünk; a válasz fejlécében visszaadjuk, és
a kérés közben írt minden naplósorba bekerül – így egy hibabejelentésből egy kereséssel előkerül a
kérés teljes története.

NFR-03: naplóba személyes adat nem kerül. A hozzáférési sor ezért az útvonal *mintáját* naplózza
(`/api/rendezvenyek/{rendezvenyId}`), a lekérdezési paramétereket és a fejléceket nem.
"""

import json
import logging
import re
import sys
import time
import uuid
from contextvars import ContextVar
from datetime import UTC, datetime

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app import metrika

keres_azonosito: ContextVar[str | None] = ContextVar("keres_azonosito", default=None)
_ERVENYES_AZONOSITO = re.compile(r"^[A-Za-z0-9._-]{8,64}$")
ISMERETLEN_UTVONAL = "(ismeretlen)"
hozzaferes = logging.getLogger("rendezvenynaptar.hozzaferes")

# A LogRecord saját mezői; ami ezeken felül van (extra=…), az a JSON-ba kerül
_ALAP_MEZOK = set(vars(logging.LogRecord("", 0, "", 0, "", None, None))) | {"message", "asctime"}


class JsonFormazo(logging.Formatter):
    """Egy naplósor = egy JSON-objektum: idő (UTC), szint, naplózó, üzenet, kérésazonosító, extra mezők."""

    def format(self, record: logging.LogRecord) -> str:
        sor = {
            "ido": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "szint": record.levelname,
            "naplozo": record.name,
            "uzenet": record.getMessage(),
        }
        if azonosito := keres_azonosito.get():
            sor["keres"] = azonosito
        sor.update({k: v for k, v in vars(record).items() if k not in _ALAP_MEZOK and not k.startswith("_")})
        if record.exc_info:
            sor["kivetel"] = self.formatException(record.exc_info)
        return json.dumps(sor, ensure_ascii=False, default=str)


def beallit(formatum: str, szint: str = "INFO") -> None:
    """A gyökérnaplózó beállítása: `json` (élesben) vagy `szoveg` (fejlesztéskor)."""
    kezelo = logging.StreamHandler(sys.stdout)
    if formatum == "json":
        kezelo.setFormatter(JsonFormazo())
    else:
        kezelo.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    gyoker = logging.getLogger()
    gyoker.handlers[:] = [kezelo]
    gyoker.setLevel(szint)
    # A uvicorn saját hozzáférési naplója helyett a miénket használjuk (útvonalminta, időtartam, azonosító)
    logging.getLogger("uvicorn.access").disabled = True


def utvonal_minta(scope: Scope) -> str:
    """Az útvonal mintája (`/api/rendezvenyek/{rendezvenyId}`), hogy a metrikák címkéi ne
    robbanjanak szét azonosítónként, és a naplóba ne kerüljön konkrét érték. A választ kiszolgáló
    útvonalat a router a kérés hatókörébe (`scope["route"]`) írja; ha nincs ilyen, az út ismeretlen."""
    return getattr(scope.get("route"), "path", ISMERETLEN_UTVONAL)


class KeresNaplo:
    """ASGI-köztes réteg: kérésazonosító, hozzáférési naplósor, kérésmetrikák (latencia, forgalom, hiba)."""

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        kapott = dict(scope.get("headers", [])).get(b"x-request-id", b"").decode("latin-1")
        azonosito = kapott if _ERVENYES_AZONOSITO.match(kapott) else uuid.uuid4().hex
        token = keres_azonosito.set(azonosito)
        kezdes = time.perf_counter()
        allapot = 500  # ha a válasz el sem indul, az kiszolgálói hiba

        async def kuld(uzenet: Message) -> None:
            nonlocal allapot
            if uzenet["type"] == "http.response.start":
                allapot = uzenet["status"]
                uzenet.setdefault("headers", []).append((b"x-request-id", azonosito.encode()))
            await send(uzenet)

        try:
            await self.app(scope, receive, kuld)
        finally:
            ido = time.perf_counter() - kezdes
            minta = utvonal_minta(scope)
            metrika.keres_megfigyel(scope["method"], minta, allapot, ido)
            if minta not in metrika.NEM_NAPLOZOTT:
                hozzaferes.info(
                    "%s %s %d",
                    scope["method"],
                    minta,
                    allapot,
                    extra={
                        "modszer": scope["method"],
                        "utvonal": minta,
                        "allapot": allapot,
                        "ms": round(ido * 1000, 1),
                    },
                )
            keres_azonosito.reset(token)
