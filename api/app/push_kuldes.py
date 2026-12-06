"""Push-értesítések küldése az Expo push szolgáltatásán át (SPEC 005, REQ-406, REQ-407).

A munkás a `kimeno_push` sorból legfeljebb 100-asával küld (az Expo kérésenkénti korlátja). A válaszban
kérésenként jegyet (ticket) kap; „DeviceNotRegistered” hibánál az eszköz többé nem kap értesítést, ezért
a feliratkozásait töröljük. A jegyekhez tartozó nyugtákat (receipt) 15 perc múlva kérdezzük le, mert a
kézbesítési hiba csak ott derül ki (Expo-dokumentáció: „Send notifications with the Expo Push Service”).
"""

import logging
from datetime import UTC, datetime, timedelta
from typing import Protocol, cast

import httpx
from sqlalchemy import CursorResult, delete, select
from sqlalchemy.orm import Session

from app.modulok.push.models import KimenoPush, PushFeliratkozas
from app.modulok.rendezvenyek.models import Rendezveny

log = logging.getLogger("rendezvenynaptar.push")
KULDES_CIM = "https://exp.host/--/api/v2/push/send"
NYUGTA_CIM = "https://exp.host/--/api/v2/push/getReceipts"
CSOMAG = 100  # az Expo legfeljebb 100 üzenetet fogad kérésenként
NYUGTA_CSOMAG = 1000
NYUGTA_VARAKOZAS = timedelta(minutes=15)
LEGTOBB_PROBALKOZAS = 6
NEM_REGISZTRALT = "DeviceNotRegistered"


class PushSzolgaltatas(Protocol):
    def kuld(self, uzenetek: list[dict]) -> list[dict]: ...
    def nyugtak(self, jegyek: list[str]) -> dict[str, dict]: ...


class ExpoPush:
    def __init__(self, kliens: httpx.Client | None = None, hozzaferes: str | None = None):
        fejlec = {"Accept": "application/json"}
        if hozzaferes:  # az Expo „enhanced push security” beállításához
            fejlec["Authorization"] = f"Bearer {hozzaferes}"
        self.kliens = kliens or httpx.Client(timeout=20, headers=fejlec)

    def kuld(self, uzenetek: list[dict]) -> list[dict]:
        v = self.kliens.post(KULDES_CIM, json=uzenetek)
        v.raise_for_status()
        return v.json()["data"]

    def nyugtak(self, jegyek: list[str]) -> dict[str, dict]:
        v = self.kliens.post(NYUGTA_CIM, json={"ids": jegyek})
        v.raise_for_status()
        return v.json()["data"]


def _elfelejt(s: Session, token: str) -> None:
    s.execute(delete(PushFeliratkozas).where(PushFeliratkozas.token == token))


def kuld(s: Session, szolg: PushSzolgaltatas, most: datetime | None = None) -> int:
    """Egy csomag függő push küldése; a sikeresen átadottak száma. A hívó véglegesít."""
    most = most or datetime.now(UTC)
    sorok = s.scalars(
        select(KimenoPush)
        .where(
            KimenoPush.elkuldve.is_(None),
            KimenoPush.kovetkezo_probalkozas <= most,
            KimenoPush.probalkozas < LEGTOBB_PROBALKOZAS,
        )
        .order_by(KimenoPush.id)
        .limit(CSOMAG)
        .with_for_update(skip_locked=True)
    ).all()
    if not sorok:
        return 0
    for sor in sorok:
        sor.probalkozas += 1
    try:
        jegyek = szolg.kuld(
            [{"to": r.token, "title": r.cim, "body": r.szoveg, "data": r.adat} for r in sorok]
        )
    except httpx.HTTPError as e:  # 429, 5xx, hálózat: az egész csomag később újra
        for sor in sorok:
            sor.hiba = type(e).__name__
            sor.kovetkezo_probalkozas = most + timedelta(minutes=2 ** max(sor.probalkozas - 1, 0))
        log.warning("push-küldés sikertelen (%d üzenet): %s", len(sorok), type(e).__name__)
        return 0
    siker = 0
    for sor, jegy in zip(sorok, jegyek, strict=True):
        if jegy.get("status") == "ok":
            sor.elkuldve, sor.jegy, sor.hiba = most, jegy.get("id"), None
            siker += 1
            continue
        hiba = (jegy.get("details") or {}).get("error") or "ismeretlen"
        sor.hiba = hiba
        if hiba == NEM_REGISZTRALT:  # az eszköz nem fogad többet: nem próbáljuk újra
            sor.elkuldve = most
            _elfelejt(s, sor.token)
        else:
            sor.kovetkezo_probalkozas = most + timedelta(minutes=2 ** max(sor.probalkozas - 1, 0))
    return siker


def nyugtaz(s: Session, szolg: PushSzolgaltatas, most: datetime | None = None) -> int:
    """A 15 percnél régebben átadott üzenetek nyugtái; DeviceNotRegistered esetén a token feliratkozásai
    törlődnek. A feldolgozott nyugták száma."""
    most = most or datetime.now(UTC)
    sorok = s.scalars(
        select(KimenoPush)
        .where(
            KimenoPush.jegy.is_not(None),
            KimenoPush.nyugtazva.is_(None),
            KimenoPush.elkuldve <= most - NYUGTA_VARAKOZAS,
        )
        .limit(NYUGTA_CSOMAG)
        .with_for_update(skip_locked=True)
    ).all()
    if not sorok:
        return 0
    try:
        nyugtak = szolg.nyugtak([r.jegy for r in sorok if r.jegy])
    except httpx.HTTPError as e:
        log.warning("push-nyugták lekérése sikertelen: %s", type(e).__name__)
        return 0
    for sor in sorok:
        nyugta = nyugtak.get(sor.jegy or "")
        if nyugta is None:  # még nincs nyugta (24 óra után az Expo törli)
            if sor.elkuldve and most - sor.elkuldve > timedelta(hours=24):
                sor.nyugtazva = most
            continue
        sor.nyugtazva = most
        if nyugta.get("status") == "error":
            sor.hiba = (nyugta.get("details") or {}).get("error") or "ismeretlen"
            if sor.hiba == NEM_REGISZTRALT:
                _elfelejt(s, sor.token)
    return len(sorok)


def lejart_feliratkozasok_torlese(s: Session, most: datetime | None = None) -> int:
    """REQ-407: a véget ért rendezvények feliratkozásai egy nappal a befejezés után törlődnek."""
    most = most or datetime.now(UTC)
    lejart = select(Rendezveny.id).where(Rendezveny.befejezes < most - timedelta(days=1))
    eredmeny = s.execute(delete(PushFeliratkozas).where(PushFeliratkozas.rendezveny_id.in_(lejart)))
    return cast(CursorResult, eredmeny).rowcount
