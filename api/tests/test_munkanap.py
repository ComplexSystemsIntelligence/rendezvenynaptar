"""Munkanap-számítás (REQ-209, K-03b, K-12): Mt. 102. § és a munkarend-rendeletek áthelyezései."""

from datetime import date

import pytest

from app.munkanap import kovetkezo_munkanap, munkanap, munkanapok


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
