"""10. lépés: jóváhagyás és visszaküldés jogosultsággal (REQ-023, REQ-024, REQ-025)."""

from datetime import datetime


def test_ac023a_jovahagyas_rogziti_a_jovahagyot_es_az_idot(sz, rendezveny):
    """AC-023a (REQ-023)."""
    rid = rendezveny("bekuldott")
    j = sz.kliens(sz.jovahagyo).post(f"/api/rendezvenyek/{rid}/jovahagyas").json()
    assert j["allapot"] == "jovahagyott"
    assert j["jovahagyta"] == "Jóváhagyó János"
    assert datetime.fromisoformat(j["jovahagyva"]).tzinfo is not None


def test_ac024a_indoklas_nelkul_nem_kuldheto_vissza(sz, rendezveny):
    """AC-024a (REQ-024)."""
    rid = rendezveny("bekuldott")
    k = sz.kliens(sz.jovahagyo)
    r = k.post(f"/api/rendezvenyek/{rid}/visszakuldes", json={})
    assert r.status_code == 422 and r.json()["hibak"][0]["mezo"] == "indoklas"
    assert k.post(f"/api/rendezvenyek/{rid}/visszakuldes", json={"indoklas": "  "}).status_code == 422


def test_req024_visszakuldes_indoklassal_es_ertesitessel(sz, rendezveny, ertesito):
    rid = rendezveny("bekuldott")
    r = sz.kliens(sz.jovahagyo).post(
        f"/api/rendezvenyek/{rid}/visszakuldes", json={"indoklas": "Kérem a pontos teremszámot."}
    )
    assert r.json()["allapot"] == "visszakuldott"
    assert r.json()["visszakuldes_indoklasa"] == "Kérem a pontos teremszámot."
    assert ertesito.kuldott[-1] == (
        ["szervezo@teszt.hu"],
        "Visszaküldve: Nyílt nap",
        "Kérem a pontos teremszámot.",
    )


def test_ac025a_masik_egyseg_jovahagyoja_403(sz, rendezveny):
    """AC-025a (REQ-025): a másik egység jóváhagyója számára a rendezvény még nem is látható → 404;
    ha látja (jóváhagyott), a művelet akkor is 403."""
    rid = rendezveny("bekuldott")
    assert sz.kliens(sz.mas_jovahagyo).post(f"/api/rendezvenyek/{rid}/jovahagyas").status_code == 404
    rid2 = rendezveny("jovahagyott")
    assert sz.kliens(sz.mas_jovahagyo).post(f"/api/rendezvenyek/{rid2}/lemondas").status_code == 403


def test_req025_szervezo_nem_hagyhatja_jova_a_sajatjat(sz, rendezveny):
    rid = rendezveny("bekuldott")
    assert sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/jovahagyas").status_code == 403


def test_req024_visszakuldott_ujra_bekuldheto_es_jovahagyasnal_indoklas_torlodik(sz, rendezveny):
    rid = rendezveny("visszakuldott")
    sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/bekuldes")
    j = sz.kliens(sz.jovahagyo).post(f"/api/rendezvenyek/{rid}/jovahagyas").json()
    assert j["allapot"] == "jovahagyott" and j["visszakuldes_indoklasa"] is None
