"""11. lépés: módosítás állapottól függően (REQ-022)."""

import pytest


def test_piszkozat_szabadon_modosithato(sz, rendezveny):
    rid = rendezveny()
    r = sz.kliens(sz.szervezo).patch(
        f"/api/rendezvenyek/{rid}",
        json={"cim": "Nyílt nap 2027", "felelosok": [{"nev": "Új Felelős", "email": "uj@teszt.hu"}]},
    )
    assert r.status_code == 200
    assert r.json()["cim"] == "Nyílt nap 2027" and r.json()["felelosok"][0]["nev"] == "Új Felelős"


def test_ac022a_bekuldott_idopont_nem_modosithato(sz, rendezveny):
    """AC-022a (REQ-022)."""
    rid = rendezveny("bekuldott")
    r = sz.kliens(sz.szervezo).patch(f"/api/rendezvenyek/{rid}", json={"kezdes": "2027-05-11T10:00:00+02:00"})
    assert r.status_code == 409
    assert (
        sz.kliens(sz.szervezo).get(f"/api/rendezvenyek/{rid}").json()["kezdes"] == "2027-05-10T10:00:00+02:00"
    )


def test_req022_bekuldottnal_a_megjegyzes_modosithato(sz, rendezveny):
    rid = rendezveny("bekuldott")
    r = sz.kliens(sz.szervezo).patch(f"/api/rendezvenyek/{rid}", json={"megjegyzes": "A büfé 9-kor nyit."})
    assert r.status_code == 200 and r.json()["megjegyzes"] == "A büfé 9-kor nyit."


@pytest.mark.parametrize("allapot", ["jovahagyott", "lemondott"])
def test_req028_k05_dontesig_jovahagyott_es_lemondott_sem_modosithato(sz, rendezveny, allapot):
    """REQ-028 a K-05 döntésére vár: addig a jóváhagyott rendezvény időpontja sem változhat."""
    rid = rendezveny(allapot)
    r = sz.kliens(sz.szervezo).patch(f"/api/rendezvenyek/{rid}", json={"helyszin": "Aula"})
    assert r.status_code == 409


def test_visszakuldott_szerkesztheto(sz, rendezveny):
    rid = rendezveny("visszakuldott")
    assert (
        sz.kliens(sz.szervezo)
        .patch(f"/api/rendezvenyek/{rid}", json={"helyszin": "B épület, 101"})
        .status_code
        == 200
    )


def test_nfr04_csak_szervezo_modosithat(sz, rendezveny):
    rid = rendezveny()
    assert sz.kliens(sz.jovahagyo).patch(f"/api/rendezvenyek/{rid}", json={"cim": "X"}).status_code == 403
