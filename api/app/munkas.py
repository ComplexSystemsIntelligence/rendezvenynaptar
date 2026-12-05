"""Háttérfolyamat: a kimenő értesítések küldése és az emlékeztetők (REQ-021, REQ-024, REQ-026, REQ-027).

Indítás: `uv run python -m app.munkas` (ugyanabból a kódbázisból, ADR-0001). Több példányban is futhat:
a sorokat `FOR UPDATE SKIP LOCKED` zárral veszi ki, így két munkás nem küldi el kétszer ugyanazt.
"""

import logging
import smtplib
import time
from datetime import UTC, date, datetime, timedelta
from email.message import EmailMessage
from typing import Protocol

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import db, modellek  # noqa: F401 – minden modell betöltése
from app.config import beallitasok
from app.ertesites import KimenoSorErtesito
from app.modulok.ertesites.models import Emlekezteto, KimenoErtesites
from app.modulok.jogosultsag.models import Szerep
from app.modulok.jogosultsag.service import egyseg_szerepei
from app.modulok.jovahagyas.models import NaploBejegyzes
from app.modulok.rendezvenyek.models import Allapot, Rendezveny
from app.sema import BUDAPEST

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


def munkanapok(tol: date, ig: date) -> int:
    """Munkanapok száma (tol, ig] között – hétfőtől péntekig. Ünnepnapok: nyitott kérdés (K-03)."""
    n, nap = 0, tol
    while nap < ig:
        nap += timedelta(days=1)
        n += nap.weekday() < 5
    return n


def emlekeztet(s: Session, ertesito: KimenoSorErtesito, n_munkanap: int, most: datetime | None = None) -> int:
    """REQ-026: ha egy beküldött rendezvényről N munkanapon belül nem született döntés, emlékeztető
    megy a jóváhagyóknak és az egységgazdának – beküldésenként egyszer."""
    most = most or datetime.now(UTC)
    utolso_bekuldes = (
        select(NaploBejegyzes.rendezveny_id, func.max(NaploBejegyzes.idopont).label("bekuldve"))
        .where(NaploBejegyzes.uj_allapot == Allapot.bekuldott)
        .group_by(NaploBejegyzes.rendezveny_id)
        .subquery()
    )
    sorok = s.execute(
        select(Rendezveny, utolso_bekuldes.c.bekuldve)
        .join(utolso_bekuldes, utolso_bekuldes.c.rendezveny_id == Rendezveny.id)
        .where(Rendezveny.allapot == Allapot.bekuldott)
    ).all()
    db_ = 0
    for r, bekuldve in sorok:
        if munkanapok(bekuldve.astimezone(BUDAPEST).date(), most.astimezone(BUDAPEST).date()) <= n_munkanap:
            continue
        if s.scalar(select(Emlekezteto.id).filter_by(rendezveny_id=r.id, bekuldve=bekuldve)):
            continue
        cimzettek = [
            f.email
            for sz in (Szerep.jovahagyo, Szerep.egysegazda)
            for f in egyseg_szerepei(s, r.egyseg_id, sz)
        ]
        ertesito.kuld(
            cimzettek,
            f"Emlékeztető: döntésre vár – {r.cim}",
            f"A rendezvény {n_munkanap} munkanapnál régebben vár jóváhagyásra.",
        )
        s.add(Emlekezteto(rendezveny_id=r.id, bekuldve=bekuldve))
        db_ += 1
    return db_


def kuldo_beallitasbol() -> Kuldo:
    b = beallitasok()
    if b.smtp_gazda:
        return SmtpKuldo(b.smtp_gazda, b.smtp_port, b.smtp_felado)

    class NaploKuldo:
        def kuld(self, cimzettek: list[str], targy: str, szoveg: str) -> None:
            log.info("(SMTP nincs beállítva) értesítés: %s – %d címzett", targy, len(cimzettek))

    return NaploKuldo()


def fut(egyszer: bool = False, varakozas: float = 10.0) -> None:
    b, kuldo = beallitasok(), kuldo_beallitasbol()
    db.motor()
    while True:
        with Session(db.motor()) as s:
            if b.emlekezteto_munkanap is not None:  # K-03 eldöntéséig kikapcsolva
                emlekeztet(s, KimenoSorErtesito(s), b.emlekezteto_munkanap)
            kuld_fuggoket(s, kuldo)
            s.commit()
        if egyszer:
            return
        time.sleep(varakozas)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    fut()
