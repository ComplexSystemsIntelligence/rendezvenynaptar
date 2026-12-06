"""Háttérfolyamat: a kimenő értesítések küldése (REQ-090, ADR-0005) és a teendő-emlékeztetők (REQ-211).

K-11 döntése: az emlékeztetők a rendezvények teendőihez (szervezési igényeihez) tartoznak. A munkás a
határidő előtt EMLEKEZTETO_MUNKANAP munkanappal (REQ-209 szerinti munkanapokkal) a rendezvény felelőseinek
egy levelet küld a közelgő teendőkről; teendőnként és határidőnként egyszer.

Indítás: `uv run python -m app.munkas` (ugyanabból a kódbázisból, ADR-0001). Több példányban is futhat:
a sorokat `FOR UPDATE SKIP LOCKED` zárral veszi ki, így két munkás nem küldi el kétszer ugyanazt.
"""

import logging
import smtplib
import time
from collections import defaultdict
from datetime import UTC, date, datetime, timedelta
from email.message import EmailMessage
from typing import Protocol
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import db, modellek, push_kuldes  # noqa: F401 – minden modell betöltése
from app.config import beallitasok
from app.ertesites import Ertesito, KimenoSorErtesito
from app.modulok.ertesites.models import KimenoErtesites, TeendoEmlekezteto
from app.modulok.igenyek.models import SzervezesiIgeny
from app.modulok.rendezvenyek.models import Allapot, Rendezveny
from app.munkanap import munkanapok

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


BUDAPEST = ZoneInfo("Europe/Budapest")
TIPUS_NEV = {"helyszin": "helyszín", "technika": "technika", "ellatas": "ellátás", "egyeb": "egyéb"}


def emlekeztetok(s: Session, ertesito: Ertesito, ma: date, munkanap_elotte: int) -> int:
    """REQ-211: a legfeljebb `munkanap_elotte` munkanapon belül esedékes teendőkről emlékeztető a rendezvény
    felelőseinek, rendezvényenként egy levélben; a lemondott rendezvények teendőiről nem. A küldött
    teendők száma. A hívó véglegesít (a levél a kimenő sorba kerül, ugyanabban a tranzakcióban)."""
    mar_ment = (
        select(TeendoEmlekezteto.id)
        .where(
            TeendoEmlekezteto.igeny_id == SzervezesiIgeny.id,
            TeendoEmlekezteto.hatarido == SzervezesiIgeny.hatarido,
        )
        .exists()
    )
    jeloltek = s.execute(
        select(SzervezesiIgeny, Rendezveny)
        .join(Rendezveny, Rendezveny.id == SzervezesiIgeny.rendezveny_id)
        .where(Rendezveny.allapot != Allapot.lemondott, SzervezesiIgeny.hatarido >= ma, ~mar_ment)
        .order_by(SzervezesiIgeny.hatarido, SzervezesiIgeny.id)
        .with_for_update(of=SzervezesiIgeny, skip_locked=True)
    ).all()
    esedekes: dict[int, list[SzervezesiIgeny]] = defaultdict(list)
    rendezvenyek: dict[int, Rendezveny] = {}
    for igeny, r in jeloltek:
        if munkanapok(ma, igeny.hatarido) <= munkanap_elotte:
            esedekes[r.id].append(igeny)
            rendezvenyek[r.id] = r
    db_kuldott = 0
    for rid, teendok in esedekes.items():
        r = rendezvenyek[rid]
        cimzettek = [f.email for f in r.felelosok]
        if not cimzettek:
            log.warning("teendő-emlékeztető: a #%d rendezvénynek nincs felelőse", rid)
            continue
        sorok = [
            f"- {i.hatarido:%Y.%m.%d.}: {TIPUS_NEV[i.tipus.value]} – {i.leiras} (felelős: {i.felelos_nev})"
            for i in teendok
        ]
        kezdes = r.kezdes.astimezone(BUDAPEST)
        ertesito.kuld(
            cimzettek,
            f"Közelgő teendők: {r.cim}",
            f"A(z) „{r.cim}” rendezvény ({kezdes:%Y.%m.%d. %H:%M}) teendői közül ezek határideje közeleg:\n\n"
            + "\n".join(sorok)
            + "\n\nEz automatikus emlékeztető a rendezvénynaptárból.",
        )
        s.add_all(TeendoEmlekezteto(igeny_id=i.id, hatarido=i.hatarido) for i in teendok)
        db_kuldott += len(teendok)
    return db_kuldott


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
    expo = push_kuldes.ExpoPush(hozzaferes=beallitasok().expo_token)
    db.motor()
    while True:
        b = beallitasok()
        if b.emlekezteto_munkanap:
            with Session(db.motor()) as s:
                emlekeztetok(s, KimenoSorErtesito(s), datetime.now(BUDAPEST).date(), b.emlekezteto_munkanap)
                s.commit()
        with Session(db.motor()) as s:
            kuld_fuggoket(s, kuldo)
            s.commit()
        if b.push_kuldes:  # SPEC 005: push az Expo szolgáltatásán át; élesben PUSH_KULDES=igen
            with Session(db.motor()) as s:
                push_kuldes.kuld(s, expo)
                push_kuldes.nyugtaz(s, expo)
                push_kuldes.lejart_feliratkozasok_torlese(s)
                s.commit()
        if egyszer:
            return
        time.sleep(varakozas)


if __name__ == "__main__":
    from app import naplo

    naplo.beallit(beallitasok().naplo_formatum, beallitasok().naplo_szint)
    fut()
