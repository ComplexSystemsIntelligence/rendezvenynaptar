"""8. lépés: az állapotgép táblázata és a napló (REQ-020, REQ-022…024, REQ-027, NFR-05).

Egységteszt: minden állapot × minden művelet (5 × 5 = 25 eset), adatbázis nélkül."""

import pytest

from app.modulok.jovahagyas.allapotgep import ATMENETEK, Muvelet, TiltottAtmenet, kovetkezo
from app.modulok.rendezvenyek.models import Allapot as A

ELVART = {
    (A.piszkozat, Muvelet.bekuldes): A.bekuldott,
    (A.visszakuldott, Muvelet.bekuldes): A.bekuldott,
    (A.bekuldott, Muvelet.visszavonas): A.piszkozat,
    (A.bekuldott, Muvelet.jovahagyas): A.jovahagyott,
    (A.bekuldott, Muvelet.visszakuldes): A.visszakuldott,
    (A.piszkozat, Muvelet.lemondas): A.lemondott,
    (A.bekuldott, Muvelet.lemondas): A.lemondott,
    (A.jovahagyott, Muvelet.lemondas): A.lemondott,
    (A.visszakuldott, Muvelet.lemondas): A.lemondott,
}


@pytest.mark.parametrize("allapot", list(A))
@pytest.mark.parametrize("muvelet", list(Muvelet))
def test_minden_allapot_es_muvelet(allapot, muvelet):
    if (allapot, muvelet) in ELVART:
        assert kovetkezo(allapot, muvelet) == ELVART[(allapot, muvelet)]
    else:
        with pytest.raises(TiltottAtmenet):
            kovetkezo(allapot, muvelet)


def test_a_tablazat_pontosan_az_elvart():
    assert ATMENETEK == ELVART


def test_nfr05_minden_atmenet_naplozva(sz, rendezveny):
    rid = rendezveny("visszakuldott")
    sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/bekuldes")
    sz.kliens(sz.jovahagyo).post(f"/api/rendezvenyek/{rid}/jovahagyas")
    naplo = sz.kliens(sz.jovahagyo).get(f"/api/rendezvenyek/{rid}/naplo").json()
    assert [(n["regi_allapot"], n["uj_allapot"], n["felhasznalo"]) for n in naplo] == [
        ("piszkozat", "bekuldott", "Szervező Szilvia"),
        ("bekuldott", "visszakuldott", "Jóváhagyó János"),
        ("visszakuldott", "bekuldott", "Szervező Szilvia"),
        ("bekuldott", "jovahagyott", "Jóváhagyó János"),
    ]
    assert naplo[1]["megjegyzes"] == "Hiányzik a helyszín pontos megnevezése."
    assert naplo[0]["idopont"].endswith(("+01:00", "+02:00"))


def test_nfr05_naplot_csak_az_egyseg_jovahagyoja_latja(sz, rendezveny):
    rid = rendezveny("bekuldott")
    assert sz.kliens(sz.szervezo).get(f"/api/rendezvenyek/{rid}/naplo").status_code == 403


def test_tiltott_atmenet_409_es_nem_valtoztat(sz, rendezveny):
    rid = rendezveny()
    r = sz.kliens(sz.jovahagyo).post(f"/api/rendezvenyek/{rid}/jovahagyas")
    assert r.status_code == 409
    assert r.headers["content-type"].startswith("application/problem+json")
    assert sz.kliens(sz.szervezo).get(f"/api/rendezvenyek/{rid}").json()["allapot"] == "piszkozat"
