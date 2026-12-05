"""Lista és részletek láthatóság szerint (REQ-042; ADR-0006, K-13: bejelentkezve minden rendezvény látható,
a láthatóság a nyilvánosság felé dönt)."""

import pytest


def _lathato(sz, ki, rid) -> bool:
    """Bejelentkezett munkatárs: az adatlap; látogató: a nyilvános lista (REQ-040)."""
    if ki is None:
        lista = sz.kliens(None).get("/api/public/events", params={"tol": "2027-05-01T00:00:00+02:00"}).json()
        return rid in {e["id"] for e in lista}
    return sz.kliens(ki).get(f"/api/rendezvenyek/{rid}").status_code == 200


def test_req042_piszkozatot_minden_munkatars_latja(sz, rendezveny):
    """Közös karbantartás: a piszkozat is közös munka, minden bejelentkezett munkatárs látja."""
    rid = rendezveny()
    assert _lathato(sz, sz.munkatars, rid) and _lathato(sz, sz.gtk_szervezo, rid)
    assert not _lathato(sz, None, rid)


@pytest.mark.parametrize(
    ("lathatosag", "munkatars", "latogato"),
    [("nyilvanos", True, True), ("egyetemi", True, False), ("egysegen_beluli", True, False)],
)
def test_req042_kozzetett_lathatosag_szerint(sz, rendezveny, lathatosag, munkatars, latogato):
    rid = rendezveny("kozzetett", lathatosag=lathatosag)
    assert _lathato(sz, sz.munkatars, rid) is munkatars
    assert _lathato(sz, None, rid) is latogato


def test_nem_letezo_404(sz):
    assert sz.kliens(sz.munkatars).get("/api/rendezvenyek/9999").status_code == 404


def test_req042_lista_szurve(sz, rendezveny):
    rendezveny(cim="Piszkozat")
    rendezveny("kozzetett", cim="Egyetemi", lathatosag="egyetemi")
    rendezveny("kozzetett", cim="Belső", lathatosag="egysegen_beluli")
    cimek = {r["cim"] for r in sz.kliens(sz.munkatars).get("/api/rendezvenyek").json()}
    assert cimek == {"Piszkozat", "Egyetemi", "Belső"}, "K-13: bejelentkezve minden rendezvény"
    cimek = {r["cim"] for r in sz.kliens(sz.szervezo).get("/api/rendezvenyek").json()}
    assert cimek == {"Piszkozat", "Egyetemi", "Belső"}


def test_lista_szurese_allapotra_es_egysegre(sz, rendezveny):
    rendezveny(cim="A")
    rendezveny("kozzetett", cim="B")
    k = sz.kliens(sz.munkatars)
    assert [r["cim"] for r in k.get("/api/rendezvenyek", params={"allapot": "kozzetett"}).json()] == ["B"]
    assert k.get("/api/rendezvenyek", params={"egyseg": sz.gtk.id}).json() == []
