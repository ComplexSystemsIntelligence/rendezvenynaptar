"""A nyilvános API sebességkorlátja (NFR-04): kliensenkénti tokenvödör, memóriában.

Egy példánynál ez elég; több példány mögött a korlátot a fordított proxy vagy egy közös tár
(például Redis) adja – ez a 16. modul döntése.
A távoli MCP-végpontra (/mcp, REQ-122) is vonatkozik.
Túllépéskor 429, RFC 9457 hibával és Retry-After fejléccel."""

import math
import time
from collections import OrderedDict

from starlette.types import ASGIApp, Receive, Scope, Send

from app.hibak import problema_valasz


class Vodor:
    def __init__(self, perc: int, max_kliens: int = 10_000):
        self.kapacitas, self.utem = perc, perc / 60.0
        self.kliensek: OrderedDict[str, tuple[float, float]] = OrderedDict()
        self.max_kliens = max_kliens

    def enged(self, kulcs: str, most: float | None = None) -> float:
        """0, ha engedélyezett; különben a várakozás másodpercben."""
        most = time.monotonic() if most is None else most
        tokenek, utoljara = self.kliensek.pop(kulcs, (float(self.kapacitas), most))
        tokenek = min(self.kapacitas, tokenek + (most - utoljara) * self.utem)
        if tokenek >= 1:
            self.kliensek[kulcs] = (tokenek - 1, most)
            varakozas = 0.0
        else:
            self.kliensek[kulcs] = (tokenek, most)
            varakozas = (1 - tokenek) / self.utem
        while len(self.kliensek) > self.max_kliens:
            self.kliensek.popitem(last=False)
        return varakozas


class NyilvanosKorlat:
    def __init__(self, app: ASGIApp, perc: int, elotagok: tuple[str, ...] = ("/api/public/", "/mcp")):
        self.app, self.vodor, self.elotagok = app, Vodor(perc), elotagok

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http" and scope["path"].startswith(self.elotagok):
            kliens = (scope.get("client") or ("ismeretlen", 0))[0]
            if (varakozas := self.vodor.enged(kliens)) > 0:
                v = problema_valasz(429, "Túl sok kérés; próbáld újra később.")
                v.headers["Retry-After"] = str(math.ceil(varakozas))
                await v(scope, receive, send)
                return
        await self.app(scope, receive, send)
