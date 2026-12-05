"""Az állapotgép közös karbantartás mellett (REQ-203, REQ-027, NFR-05; ADR-0006).

Egységteszt: minden állapot × minden művelet (3 × 3 = 9 eset), adatbázis nélkül."""

import pytest

from app.modulok.munkafolyamat.allapotgep import ATMENETEK, Muvelet, TiltottAtmenet, kovetkezo
from app.modulok.rendezvenyek.models import Allapot as A

ELVART = {
    (A.piszkozat, Muvelet.kozzetetel): A.kozzetett,
    (A.kozzetett, Muvelet.visszavonas): A.piszkozat,
    (A.piszkozat, Muvelet.lemondas): A.lemondott,
    (A.kozzetett, Muvelet.lemondas): A.lemondott,
}


@pytest.mark.db_nelkul
@pytest.mark.parametrize("allapot", list(A))
@pytest.mark.parametrize("muvelet", list(Muvelet))
def test_minden_allapot_es_muvelet(allapot, muvelet):
    if (allapot, muvelet) in ELVART:
        assert kovetkezo(allapot, muvelet) == ELVART[(allapot, muvelet)]
    else:
        with pytest.raises(TiltottAtmenet):
            kovetkezo(allapot, muvelet)


@pytest.mark.db_nelkul
def test_tiltott_atmenet_uzenete_megnevezi_a_muveletet_es_az_allapotot():
    with pytest.raises(TiltottAtmenet, match="„visszavonas” nem megengedett „piszkozat” állapotban"):
        kovetkezo(A.piszkozat, Muvelet.visszavonas)


@pytest.mark.db_nelkul
def test_a_tablazat_pontosan_az_elvart():
    assert ATMENETEK == ELVART


def test_ac203a_kozzetetel_jovahagyas_nelkul_azonnal_nyilvanos(sz, rendezveny):
    """AC-203a (REQ-203)."""
    rid = rendezveny(ki=sz.munkatars)
    latogato = sz.kliens(None)
    assert latogato.get("/api/public/events", params={"tol": "2027-05-01T00:00:00+02:00"}).json() == []
    r = sz.kliens(sz.munkatars).post(f"/api/rendezvenyek/{rid}/kozzetetel")
    assert r.status_code == 200 and r.json()["allapot"] == "kozzetett"
    assert r.json()["kozzetette"] == "Munkatárs Mária"
    assert [
        e["id"]
        for e in latogato.get("/api/public/events", params={"tol": "2027-05-01T00:00:00+02:00"}).json()
    ] == [rid]


def test_req203_mas_is_visszavonhatja_a_kozzetetelt(sz, rendezveny):
    rid = rendezveny("kozzetett")
    r = sz.kliens(sz.gtk_szervezo).post(f"/api/rendezvenyek/{rid}/visszavonas")
    assert r.status_code == 200 and r.json()["allapot"] == "piszkozat"
    assert sz.kliens(None).get("/api/public/events", params={"tol": "2027-05-01T00:00:00+02:00"}).json() == []


def test_nfr05_minden_atmenet_naplozva(sz, rendezveny):
    rid = rendezveny("kozzetett")
    sz.kliens(sz.munkatars).post(f"/api/rendezvenyek/{rid}/visszavonas")
    sz.kliens(sz.gtk_szervezo).post(f"/api/rendezvenyek/{rid}/lemondas")
    naplo = sz.kliens(sz.munkatars).get(f"/api/rendezvenyek/{rid}/naplo").json()
    assert [(n["regi_allapot"], n["uj_allapot"], n["felhasznalo"]) for n in naplo] == [
        ("piszkozat", "kozzetett", "Szervező Szilvia"),
        ("kozzetett", "piszkozat", "Munkatárs Mária"),
        ("piszkozat", "lemondott", "GTK Gábor"),
    ]
    assert naplo[0]["idopont"].endswith(("+01:00", "+02:00"))


def test_tiltott_atmenet_409_es_nem_valtoztat(sz, rendezveny):
    rid = rendezveny()
    r = sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/visszavonas")
    assert r.status_code == 409
    assert r.headers["content-type"].startswith("application/problem+json")
    assert sz.kliens(sz.szervezo).get(f"/api/rendezvenyek/{rid}").json()["allapot"] == "piszkozat"


def test_regi_jovahagyasi_vegpontok_megszuntek(sz, rendezveny):
    rid = rendezveny()
    for regi in ("bekuldes", "jovahagyas", "visszakuldes"):
        assert sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/{regi}").status_code in (404, 405)
