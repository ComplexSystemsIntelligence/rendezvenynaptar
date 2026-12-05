"""Tulajdonságalapú tesztek (Hypothesis): nem egy-egy példát, hanem szabályt ellenőriznek sok,
véletlenszerűen előállított bemeneten. Adatbázis nélküliek, gyorsak."""

from datetime import date, timedelta

import pytest
from hypothesis import example, given, settings
from hypothesis import strategies as st

from app.modulok.kozzetetel.ical import _hajtogat, _szoveg
from app.modulok.munkafolyamat.allapotgep import Muvelet, TiltottAtmenet, kovetkezo
from app.modulok.rendezvenyek.models import Allapot
from app.munkanap import kovetkezo_munkanap, munkanap, munkanapok

pytestmark = pytest.mark.db_nelkul

szoveg = st.text(st.characters(codec="utf-8", exclude_categories=["Cs"]), max_size=300)
napok = st.dates(min_value=date(2026, 1, 1), max_value=date(2027, 12, 31))


@given(szoveg)
def test_rfc5545_hajtogatas_75_oktett_es_visszaallithato(s):
    """REQ-101: minden sor legfeljebb 75 oktett, és a hajtogatás visszafordítható."""
    sor = "DESCRIPTION:" + _szoveg(s)
    reszek = _hajtogat(sor).split("\r\n")
    assert all(len(r.encode("utf-8")) <= 75 for r in reszek)
    assert reszek[0] + "".join(r[1:] for r in reszek[1:]) == sor


@given(szoveg)
@example("\r")  # az első futás ezt találta: a magányos CR nyersen maradt
def test_rfc5545_kiiras_utan_nincs_nyers_sorvege(s):
    """REQ-101: a kiírt szövegben nem maradhat nyers CR vagy LF – az a tartalomsort kettévágná."""
    k = _szoveg(s)
    assert "\n" not in k and "\r" not in k


@given(napok)
def test_req209_a_kovetkezo_munkanap_munkanap_es_kozte_nincs_masik(nap):
    k = kovetkezo_munkanap(nap)
    assert k > nap and munkanap(k)
    assert not any(munkanap(nap + timedelta(days=i)) for i in range(1, (k - nap).days))
    assert (k - nap).days <= 5, "a leghosszabb munkaszüneti sorozat sem hosszabb négy napnál"


@given(napok, st.integers(0, 40), st.integers(0, 40))
def test_req209_munkanapok_szama_osszeadodik(nap, a, b):
    kozep, veg = nap + timedelta(days=a), nap + timedelta(days=a + b)
    assert munkanapok(nap, veg) == munkanapok(nap, kozep) + munkanapok(kozep, veg)


@settings(max_examples=300)
@given(st.lists(st.sampled_from(list(Muvelet)), max_size=12))
def test_req203_tetszoleges_muveletsor_utan_ervenyes_allapot_es_a_lemondas_vegleges(sorozat):
    allapot = Allapot.piszkozat
    for m in sorozat:
        try:
            uj = kovetkezo(allapot, m)
        except TiltottAtmenet:
            continue
        assert allapot != Allapot.lemondott, "lemondott állapotból nincs kiút (REQ-027)"
        allapot = uj
    assert allapot in set(Allapot)
