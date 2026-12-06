"""Beállítások környezeti változókból (12 faktoros alkalmazás).

A fejlesztői azonosítási mód élesben nem indítható (ADR-0003, NFR-04).
"""

import os
from dataclasses import dataclass
from functools import lru_cache

KORNYEZETEK = {"fejlesztes", "teszt", "eles"}
AUTH_MODOK = {"fejlesztoi", "oidc"}
NAPLO_FORMATUMOK = {"json", "szoveg"}


class KonfiguraciosHiba(RuntimeError):
    """Érvénytelen vagy veszélyes beállítás."""


@dataclass(frozen=True)
class Beallitasok:
    env: str
    auth_mode: str
    database_url: str
    secret_key: str
    munkamenet_perc: int = 480
    # Értesítések (11. modul). SMTP nélkül a munkás csak naplóz.
    smtp_gazda: str | None = None
    smtp_port: int = 25
    smtp_felado: str = "rendezvenynaptar@uni-pannon.hu"
    # REQ-211 (K-11): a teendők határideje előtt hány munkanappal menjen emlékeztető (K-03 száma: 3);
    # 0 vagy üres: nincs emlékeztető
    emlekezteto_munkanap: int | None = 3
    # Nyilvános API sebességkorlátja (NFR-04): kérés / perc / kliens – technikai alapérték (PLAN 002)
    nyilvanos_korlat_perc: int = 120
    # Beágyazás (widget): K-08 szerint bárhonnan (*); vesszővel felsorolt eredetekre szűkíthető
    cors_eredetek: tuple[str, ...] = ("*",)
    # Háttérdokumentumok fájltára (REQ-207); élesben objektumtár (16. modul)
    dokumentum_tar: str = "./tar"
    # OpenID Connect (ADR-0003)
    oidc_kiado: str | None = None
    oidc_kliens: str | None = None
    oidc_titok: str | None = None
    # Üzemeltetés (16. modul, SPEC 004): naplóformátum (json élesben) és a metrikavégpont tokenje
    naplo_formatum: str = "szoveg"
    naplo_szint: str = "INFO"
    metrika_token: str | None = None
    # Push (SPEC 005): a munkás küld-e az Expo push szolgáltatásnak; opcionális Expo hozzáférési token
    push_kuldes: bool = False
    expo_token: str | None = None

    def ellenoriz(self) -> None:
        if self.env not in KORNYEZETEK:
            raise KonfiguraciosHiba(f"ismeretlen ENV: {self.env!r}")
        if self.auth_mode not in AUTH_MODOK:
            raise KonfiguraciosHiba(f"ismeretlen AUTH_MODE: {self.auth_mode!r}")
        if self.env == "eles" and self.auth_mode == "fejlesztoi":
            raise KonfiguraciosHiba("AUTH_MODE=fejlesztoi élesben tilos (ADR-0003)")
        if self.env == "eles" and self.secret_key.startswith("fejlesztoi"):
            raise KonfiguraciosHiba("élesben saját SECRET_KEY kell")
        if self.auth_mode == "oidc" and not (self.oidc_kiado and self.oidc_kliens and self.oidc_titok):
            raise KonfiguraciosHiba("AUTH_MODE=oidc mellett OIDC_KIADO, OIDC_KLIENS és OIDC_TITOK kötelező")
        if self.naplo_formatum not in NAPLO_FORMATUMOK:
            raise KonfiguraciosHiba(f"ismeretlen NAPLO_FORMATUM: {self.naplo_formatum!r}")
        if self.metrika_token is not None and len(self.metrika_token) < 32:
            raise KonfiguraciosHiba("a METRIKA_TOKEN legalább 32 karakter legyen")


def sqlalchemy_cim(cim: str) -> str:
    """A felügyelt adatbázisok `postgres://` vagy `postgresql://` címet adnak; az SQLAlchemy ebből a
    psycopg2 meghajtót keresné, amely nincs telepítve. A meghajtót ezért kifejezetten megadjuk."""
    for elotag in ("postgres://", "postgresql://"):
        if cim.startswith(elotag):
            return "postgresql+psycopg://" + cim.removeprefix(elotag)
    return cim


def betolt() -> Beallitasok:
    env = os.environ.get("ENV", "fejlesztes")
    b = Beallitasok(
        env=env,
        auth_mode=os.environ.get("AUTH_MODE", "fejlesztoi"),
        database_url=sqlalchemy_cim(
            os.environ.get(
                "DATABASE_URL", "postgresql+psycopg://rendezveny:fejlesztoi-jelszo@localhost:5432/rendezveny"
            )
        ),
        secret_key=os.environ.get("SECRET_KEY", "fejlesztoi-titok-csak-helyben"),
        smtp_gazda=os.environ.get("SMTP_GAZDA") or None,
        smtp_port=int(os.environ.get("SMTP_PORT", "25")),
        smtp_felado=os.environ.get("SMTP_FELADO", "rendezvenynaptar@uni-pannon.hu"),
        emlekezteto_munkanap=(int(v) or None) if (v := os.environ.get("EMLEKEZTETO_MUNKANAP", "3")) else None,
        nyilvanos_korlat_perc=int(os.environ.get("NYILVANOS_KORLAT_PERC", "120")),
        cors_eredetek=tuple(e.strip() for e in os.environ.get("CORS_EREDETEK", "*").split(",") if e.strip()),
        dokumentum_tar=os.environ.get("DOKUMENTUM_TAR", "./tar"),
        oidc_kiado=os.environ.get("OIDC_KIADO") or None,
        oidc_kliens=os.environ.get("OIDC_KLIENS") or None,
        oidc_titok=os.environ.get("OIDC_TITOK") or None,
        # élesben alapértelmezésben JSON: a platform naplógyűjtője soronként egy eseményt vár
        naplo_formatum=os.environ.get("NAPLO_FORMATUM", "json" if env == "eles" else "szoveg"),
        naplo_szint=os.environ.get("NAPLO_SZINT", "INFO"),
        metrika_token=os.environ.get("METRIKA_TOKEN") or None,
        push_kuldes=os.environ.get("PUSH_KULDES", "") == "igen",
        expo_token=os.environ.get("EXPO_TOKEN") or None,
    )
    b.ellenoriz()
    return b


@lru_cache
def beallitasok() -> Beallitasok:
    return betolt()
