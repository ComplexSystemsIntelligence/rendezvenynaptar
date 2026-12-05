"""12. lépés: lemondás (REQ-027)."""

import pytest


@pytest.mark.parametrize("allapot", ["piszkozat", "bekuldott", "jovahagyott", "visszakuldott"])
def test_req027_barmely_allapotbol_lemondhato(sz, rendezveny, allapot):
    rid = rendezveny(allapot)
    assert sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/lemondas").json()["allapot"] == "lemondott"


def test_req027_jovahagyo_is_lemondhatja(sz, rendezveny):
    rid = rendezveny("jovahagyott")
    assert sz.kliens(sz.jovahagyo).post(f"/api/rendezvenyek/{rid}/lemondas").status_code == 200


def test_req027_lemondott_ujra_nem_mondhato_le(sz, rendezveny):
    rid = rendezveny("lemondott")
    assert sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/lemondas").status_code == 409


def test_req027_munkatars_nem_mondhatja_le(sz, rendezveny):
    rid = rendezveny("jovahagyott")
    assert sz.kliens(sz.munkatars).post(f"/api/rendezvenyek/{rid}/lemondas").status_code == 403
