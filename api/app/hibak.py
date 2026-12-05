"""Egységes hibaválaszok: RFC 9457 Problem Details (application/problem+json)."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

PROBLEMA = "application/problem+json"

CIMEK = {
    401: "Bejelentkezés szükséges",
    403: "Nincs jogosultság",
    404: "Nem található",
    409: "A művelet ebben az állapotban nem megengedett",
    422: "Érvénytelen adat",
    429: "Túl sok kérés",
}

# A Pydantic hibatípusai magyarul – a felület ezt mutatja a mező mellett (REQ-002)
UZENETEK = {
    "missing": "kötelező mező",
    "string_too_short": "nem lehet üres, vagy túl rövid",
    "string_too_long": "túl hosszú",
    "too_short": "legalább egy elem kell",
    "datetime_parsing": "érvénytelen időpont (ISO 8601, időzónával)",
    "datetime_from_date_parsing": "érvénytelen időpont (ISO 8601, időzónával)",
    "timezone_aware": "az időpontnak időzónát is tartalmaznia kell",
    "date_parsing": "érvénytelen dátum (ÉÉÉÉ-HH-NN)",
    "date_from_datetime_parsing": "érvénytelen dátum (ÉÉÉÉ-HH-NN)",
    "enum": "nem megengedett érték",
    "literal_error": "nem megengedett érték",
    "bool_parsing": "igaz/hamis értéket vár",
    "int_parsing": "egész számot vár",
    "extra_forbidden": "ismeretlen mező",
}


class Problema(Exception):
    """Üzleti hiba, amelyet a kezelő RFC 9457 formában ad vissza."""

    def __init__(self, status: int, detail: str, hibak: list[dict] | None = None):
        self.status, self.detail, self.hibak = status, detail, hibak


def problema_valasz(status: int, detail: str | None = None, hibak: list[dict] | None = None) -> JSONResponse:
    test: dict = {"type": "about:blank", "title": CIMEK.get(status, "Hiba"), "status": status}
    if detail:
        test["detail"] = detail
    if hibak:
        test["hibak"] = hibak
    return JSONResponse(test, status_code=status, media_type=PROBLEMA)


def _mezo(loc: tuple) -> str:
    resz = [str(x) for x in loc if x not in ("body", "query", "path")]
    return ".".join(resz) or "kérés"


def bekot(app: FastAPI) -> None:
    @app.exception_handler(Problema)
    async def _problema(_: Request, e: Problema):
        return problema_valasz(e.status, e.detail, e.hibak)

    @app.exception_handler(StarletteHTTPException)
    async def _http(_: Request, e: StarletteHTTPException):
        return problema_valasz(e.status_code, str(e.detail) if e.detail else None)

    @app.exception_handler(RequestValidationError)
    async def _ervenyesites(_: Request, e: RequestValidationError):
        hibak = []
        for h in e.errors():
            uzenet = UZENETEK.get(h["type"])
            if uzenet is None:
                # saját validátor üzenete (pl. REQ-003), „Value error, ” előtag nélkül
                uzenet = str(h.get("msg", "érvénytelen érték")).removeprefix("Value error, ")
            hibak.append({"mezo": _mezo(tuple(h["loc"])), "uzenet": uzenet})
        return problema_valasz(422, "A kérés hiányos vagy hibás adatot tartalmaz.", hibak)
