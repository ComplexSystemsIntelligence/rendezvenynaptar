"""9. lépés: beküldés, visszavonás, értesítés (REQ-020, REQ-021, REQ-022)."""

from app.modellek import Szerep, Szerepkor


def test_ac020a_bekuldes_es_ertesites_minden_jovahagyonak(sz, rendezveny, ertesito):
    """AC-020a (REQ-020, REQ-021): az egység MINDEN jóváhagyója, más egységé nem."""
    sz.s.add(Szerepkor(felhasznalo_id=sz.egysegazda.id, egyseg_id=sz.ttk.id, szerep=Szerep.jovahagyo))
    sz.s.commit()
    rid = rendezveny()
    r = sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/bekuldes")
    assert r.status_code == 200 and r.json()["allapot"] == "bekuldott"
    assert len(ertesito.kuldott) == 1
    cimzettek, targy, _ = ertesito.kuldott[0]
    assert cimzettek == ["gazda@teszt.hu", "jovahagyo@teszt.hu"]
    assert targy == "Jóváhagyásra vár: Nyílt nap"


def test_req022_visszavonas_piszkozatba(sz, rendezveny):
    rid = rendezveny("bekuldott")
    r = sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/visszavonas")
    assert r.json()["allapot"] == "piszkozat"


def test_req020_csak_szervezo_kuldhet_be(sz, rendezveny):
    rid = rendezveny()
    assert sz.kliens(sz.jovahagyo).post(f"/api/rendezvenyek/{rid}/bekuldes").status_code == 403


def test_req020_ketszer_nem_kuldheto_be(sz, rendezveny):
    rid = rendezveny("bekuldott")
    assert sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/bekuldes").status_code == 409


def test_nem_lathato_rendezveny_404(sz, rendezveny):
    rid = rendezveny()
    assert sz.kliens(sz.gtk_szervezo).post(f"/api/rendezvenyek/{rid}/bekuldes").status_code == 404
    assert sz.kliens(sz.szervezo).post("/api/rendezvenyek/9999/bekuldes").status_code == 404
