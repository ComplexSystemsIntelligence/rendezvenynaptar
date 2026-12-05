"""6. lépés: lista és részletek láthatóság szerint (REQ-042)."""

import pytest


def _lathato(sz, ki, rid) -> bool:
    return sz.kliens(ki).get(f"/api/rendezvenyek/{rid}").status_code == 200


def test_req042_piszkozatot_csak_az_egyseg_latja(sz, rendezveny):
    rid = rendezveny()
    assert _lathato(sz, sz.szervezo, rid) and _lathato(sz, sz.jovahagyo, rid)
    assert not _lathato(sz, sz.munkatars, rid) and not _lathato(sz, sz.gtk_szervezo, rid)


@pytest.mark.parametrize(
    ("lathatosag", "munkatars", "mas_egyseg"),
    [("nyilvanos", True, True), ("egyetemi", True, True), ("egysegen_beluli", False, False)],
)
def test_req042_jovahagyott_lathatosag_szerint(sz, rendezveny, lathatosag, munkatars, mas_egyseg):
    rid = rendezveny("jovahagyott", lathatosag=lathatosag)
    assert _lathato(sz, sz.munkatars, rid) is munkatars
    assert _lathato(sz, sz.gtk_szervezo, rid) is mas_egyseg
    assert _lathato(sz, sz.egysegazda, rid), "az egység tagja mindig látja"


def test_req042_nem_lathato_404_nem_403(sz, rendezveny):
    """A rejtett rendezvény létezése se derüljön ki."""
    rid = rendezveny()
    r = sz.kliens(sz.munkatars).get(f"/api/rendezvenyek/{rid}")
    assert r.status_code == 404


def test_req042_lista_szurve(sz, rendezveny):
    rendezveny(cim="Piszkozat")
    rendezveny("jovahagyott", cim="Egyetemi", lathatosag="egyetemi")
    rendezveny("jovahagyott", cim="Belső", lathatosag="egysegen_beluli")
    cimek = {r["cim"] for r in sz.kliens(sz.munkatars).get("/api/rendezvenyek").json()}
    assert cimek == {"Egyetemi"}
    cimek = {r["cim"] for r in sz.kliens(sz.szervezo).get("/api/rendezvenyek").json()}
    assert cimek == {"Piszkozat", "Egyetemi", "Belső"}


def test_lista_szurese_allapotra_es_egysegre(sz, rendezveny):
    rendezveny(cim="A")
    rendezveny("bekuldott", cim="B")
    k = sz.kliens(sz.jovahagyo)
    assert [r["cim"] for r in k.get("/api/rendezvenyek", params={"allapot": "bekuldott"}).json()] == ["B"]
    assert k.get("/api/rendezvenyek", params={"egyseg": sz.gtk.id}).json() == []
