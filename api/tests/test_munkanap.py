"""Munkanap-számítás (REQ-209, K-03b, K-12): Mt. 102. § és a munkarend-rendeletek áthelyezései."""

from datetime import date

import pytest
from dateutil.easter import easter
from hypothesis import given, settings
from hypothesis import strategies as st

from app.munkanap import husvetvasarnap, kovetkezo_munkanap, munkanap, munkanapok, munkaszuneti_napok

pytestmark = pytest.mark.db_nelkul


def test_ac209a_karacsony_utan():
    """AC-209a (REQ-209): december 24–26. munkaszüneti nap (dec. 24. 2026-tól, 2026. évi LXXII. törvény)."""
    assert kovetkezo_munkanap(date(2026, 12, 23)) == date(2026, 12, 28)


@pytest.mark.parametrize(
    ("nap", "elvart"),
    [
        (date(2026, 1, 1), False),  # újév
        (date(2026, 1, 2), False),  # áthelyezett pihenőnap
        (date(2026, 1, 10), True),  # áthelyezett munkanap (szombat)
        (date(2026, 4, 3), False),  # nagypéntek
        (date(2026, 4, 6), False),  # húsvéthétfő
        (date(2026, 5, 25), False),  # pünkösdhétfő
        (date(2026, 8, 8), True),  # áthelyezett munkanap (szombat)
        (date(2026, 8, 21), False),  # áthelyezett pihenőnap
        (date(2026, 12, 12), False),  # a 4/2026. SZCSM rendelet szerint nem munkanap
        (date(2026, 12, 24), False),
        (date(2026, 12, 7), True),  # hétköznap
    ],
)
def test_req209_2026_munkarend(nap, elvart):
    assert munkanap(nap) is elvart


def test_req209_munkanapok_szamlalasa():
    """A (tól, ig] intervallum: 22., 23., 28., 29., 30., 31. (december 31. rendes munkanap)."""
    assert munkanapok(date(2026, 12, 21), date(2026, 12, 31)) == 6


def test_k12_2027_husvet_es_unnepek_athelyezesek_nelkul():
    assert not munkanap(date(2027, 3, 26))  # nagypéntek 2027
    assert not munkanap(date(2027, 3, 29))  # húsvéthétfő 2027


# --- A mutációs tesztelés túlélőire írt tesztek (12. modul) ---

HUSVET = {
    2000: date(2000, 4, 23),
    2008: date(2008, 3, 23),
    2011: date(2011, 4, 24),
    2019: date(2019, 4, 21),
    2024: date(2024, 3, 31),
    2025: date(2025, 4, 20),
    2026: date(2026, 4, 5),
    2027: date(2027, 3, 28),
    2028: date(2028, 4, 16),
    2029: date(2029, 4, 1),
    2030: date(2030, 4, 21),
    2035: date(2035, 3, 25),
}


@pytest.mark.parametrize(("ev", "nap"), HUSVET.items())
def test_husvetvasarnap_ismert_evekben(ev, nap):
    """A túlélő mutánsok (pl. ev // 101) csak néhány évben tévednek – ezért több év, a szélsők is."""
    assert husvetvasarnap(ev) == nap


@given(st.integers(1583, 4099))
def test_husvet_vasarnap_es_marcius_22_aprilis_25_kozott(ev):
    h = husvetvasarnap(ev)
    assert h.weekday() == 6 and date(ev, 3, 22) <= h <= date(ev, 4, 25)


@settings(max_examples=1000)
@given(st.integers(1583, 4099))
def test_husvet_egyezik_egy_fuggetlen_megvalositassal(ev):
    """Orákulum: a python-dateutil független megvalósítása. A szűk tartományt ellenőrző tulajdonság
    egyes számtani mutánsokat nem fog meg – ezeket csak egy másik, megbízható számítás leplezi le."""
    assert husvetvasarnap(ev) == easter(ev)


def test_mt102_osszes_munkaszuneti_nap_2027():
    """Mt. 102. § (1): mind a tizenkét nap (2026-tól december 24-gyel), nem csak a karácsony környékiek."""
    assert munkaszuneti_napok(2027) == {
        date(2027, 1, 1),
        date(2027, 3, 15),
        date(2027, 3, 26),
        date(2027, 3, 29),
        date(2027, 5, 1),
        date(2027, 5, 17),
        date(2027, 8, 20),
        date(2027, 10, 23),
        date(2027, 11, 1),
        date(2027, 12, 24),
        date(2027, 12, 25),
        date(2027, 12, 26),
    }
