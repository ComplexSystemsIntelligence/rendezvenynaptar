"""Lemondás (REQ-027) közös karbantartás mellett: bármely munkatárs lemondhatja (REQ-203)."""

import pytest


@pytest.mark.parametrize("allapot", ["piszkozat", "kozzetett"])
def test_req027_barmely_allapotbol_lemondhato(sz, rendezveny, allapot):
    rid = rendezveny(allapot)
    assert sz.kliens(sz.munkatars).post(f"/api/rendezvenyek/{rid}/lemondas").json()["allapot"] == "lemondott"


def test_req027_lemondott_ujra_nem_mondhato_le(sz, rendezveny):
    rid = rendezveny("lemondott")
    assert sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/lemondas").status_code == 409


def test_req027_kozzetett_lemondott_nyilvanosan_latszik(sz, rendezveny):
    """A közzététel után lemondott rendezvény lemondottként marad a naptárban (a látogató tájékoztatása)."""
    rid = rendezveny("kozzetett")
    sz.kliens(sz.munkatars).post(f"/api/rendezvenyek/{rid}/lemondas")
    assert [
        e["elmarad"]
        for e in sz.kliens(None).get("/api/public/events", params={"tol": "2027-05-01T00:00:00+02:00"}).json()
    ] == [True]


def test_req027_bejelentkezes_nelkul_401(sz, rendezveny):
    rid = rendezveny()
    assert sz.kliens(None).post(f"/api/rendezvenyek/{rid}/lemondas").status_code == 401
