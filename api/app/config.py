"""Beállítások környezeti változókból (12 faktoros alkalmazás).

A fejlesztői azonosítási mód élesben nem indítható (ADR-0003, NFR-04).
"""

import os
from dataclasses import dataclass
from functools import lru_cache

KORNYEZETEK = {"fejlesztes", "teszt", "eles"}
AUTH_MODOK = {"fejlesztoi", "oidc"}


class KonfiguraciosHiba(RuntimeError):
    """Érvénytelen vagy veszélyes beállítás."""


@dataclass(frozen=True)
class Beallitasok:
    env: str
    auth_mode: str
    database_url: str
    secret_key: str
    munkamenet_perc: int = 480

    def ellenoriz(self) -> None:
        if self.env not in KORNYEZETEK:
            raise KonfiguraciosHiba(f"ismeretlen ENV: {self.env!r}")
        if self.auth_mode not in AUTH_MODOK:
            raise KonfiguraciosHiba(f"ismeretlen AUTH_MODE: {self.auth_mode!r}")
        if self.env == "eles" and self.auth_mode == "fejlesztoi":
            raise KonfiguraciosHiba("AUTH_MODE=fejlesztoi élesben tilos (ADR-0003)")
        if self.env == "eles" and self.secret_key.startswith("fejlesztoi"):
            raise KonfiguraciosHiba("élesben saját SECRET_KEY kell")


def betolt() -> Beallitasok:
    b = Beallitasok(
        env=os.environ.get("ENV", "fejlesztes"),
        auth_mode=os.environ.get("AUTH_MODE", "fejlesztoi"),
        database_url=os.environ.get(
            "DATABASE_URL", "postgresql+psycopg://rendezveny:fejlesztoi-jelszo@localhost:5432/rendezveny"
        ),
        secret_key=os.environ.get("SECRET_KEY", "fejlesztoi-titok-csak-helyben"),
    )
    b.ellenoriz()
    return b


@lru_cache
def beallitasok() -> Beallitasok:
    return betolt()
