"""Háttérfolyamat: a kimenő értesítések küldése (REQ-090, ADR-0005).

Az emlékeztető (REQ-026) a jóváhagyás megszűnésével (ADR-0006) tárgytalanná vált; az új tárgyát a K-11 dönti
el, a munkanap-számítás (app/munkanap.py, REQ-209) ehhez készen áll.

Indítás: `uv run python -m app.munkas` (ugyanabból a kódbázisból, ADR-0001). Több példányban is futhat:
a sorokat `FOR UPDATE SKIP LOCKED` zárral veszi ki, így két munkás nem küldi el kétszer ugyanazt.
"""

import logging
import smtplib
import time
from datetime import UTC, datetime, timedelta
from email.message import EmailMessage
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import db, modellek  # noqa: F401 – minden modell betöltése
from app.config import beallitasok
from app.modulok.ertesites.models import KimenoErtesites

log = logging.getLogger("rendezvenynaptar.munkas")
LEGTOBB_PROBALKOZAS = 6
CSOMAG = 50


class Kuldo(Protocol):
    def kuld(self, cimzettek: list[str], targy: str, szoveg: str) -> None: ...


class SmtpKuldo:
    def __init__(self, gazda: str, port: int, felado: str):
        self.gazda, self.port, self.felado = gazda, port, felado

    def kuld(self, cimzettek: list[str], targy: str, szoveg: str) -> None:
        uzenet = EmailMessage()
        uzenet["From"], uzenet["To"], uzenet["Subject"] = self.felado, ", ".join(cimzettek), targy
        uzenet.set_content(szoveg)
        with smtplib.SMTP(self.gazda, self.port, timeout=20) as smtp:
            smtp.send_message(uzenet)


def kovetkezo_kiseres(probalkozas: int) -> timedelta:
    """Exponenciális várakozás: 1, 2, 4, 8, 16 perc."""
    return timedelta(minutes=2 ** max(probalkozas - 1, 0))


def kuld_fuggoket(s: Session, kuldo: Kuldo, most: datetime | None = None) -> int:
    """Egy csomag függő értesítés elküldése; a sikeresek száma. A hívó véglegesít."""
    most = most or datetime.now(UTC)
    sorok = s.scalars(
        select(KimenoErtesites)
        .where(
            KimenoErtesites.elkuldve.is_(None),
            KimenoErtesites.kovetkezo_probalkozas <= most,
            KimenoErtesites.probalkozas < LEGTOBB_PROBALKOZAS,
        )
        .order_by(KimenoErtesites.id)
        .limit(CSOMAG)
        .with_for_update(skip_locked=True)
    ).all()
    siker = 0
    for sor in sorok:
        sor.probalkozas += 1
        try:
            kuldo.kuld(sor.cimzettek, sor.targy, sor.szoveg)
        except Exception as e:  # noqa: BLE001 – minden küldési hiba újrapróbálást jelent
            sor.hiba = type(e).__name__  # az ok, címzett és tartalom nélkül (NFR-03)
            sor.kovetkezo_probalkozas = most + kovetkezo_kiseres(sor.probalkozas)
            log.warning("küldés sikertelen (#%d, %d. próbálkozás): %s", sor.id, sor.probalkozas, sor.hiba)
            continue
        sor.elkuldve, sor.hiba = most, None
        siker += 1
    return siker


def kuldo_beallitasbol() -> Kuldo:
    b = beallitasok()
    if b.smtp_gazda:
        return SmtpKuldo(b.smtp_gazda, b.smtp_port, b.smtp_felado)

    class NaploKuldo:
        def kuld(self, cimzettek: list[str], targy: str, szoveg: str) -> None:
            log.info("(SMTP nincs beállítva) értesítés: %s – %d címzett", targy, len(cimzettek))

    return NaploKuldo()


def fut(egyszer: bool = False, varakozas: float = 10.0) -> None:
    kuldo = kuldo_beallitasbol()
    db.motor()
    while True:
        with Session(db.motor()) as s:
            # ADR-0006: jóváhagyás híján az emlékeztető tárgya nyitott (K-11), ezért most nem fut.
            # A munkanap-számítás (REQ-209) kész; a K-11 döntése után itt kell bekapcsolni.
            kuld_fuggoket(s, kuldo)
            s.commit()
        if egyszer:
            return
        time.sleep(varakozas)


if __name__ == "__main__":
    from app import naplo

    naplo.beallit(beallitasok().naplo_formatum, beallitasok().naplo_szint)
    fut()
