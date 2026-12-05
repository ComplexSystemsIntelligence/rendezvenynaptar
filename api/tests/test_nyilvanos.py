"""15. lépés: nyilvános lista személyes adat nélkül, szűrés egységre (REQ-040, REQ-041, REQ-043, NFR-03)."""

import json

URL = "/api/public/events"
IDOABLAK = {"tol": "2027-01-01T00:00:00+01:00", "ig": "2027-12-31T00:00:00+01:00"}


def _nyilvanos(sz, **params):
    r = sz.kliens(None).get(URL, params={**IDOABLAK, **params})
    assert r.status_code == 200
    return r.json()


def test_ac040a_jovahagyas_utan_megjelenik(sz, rendezveny):
    """AC-040a (REQ-040, REQ-041)."""
    rid = rendezveny("bekuldott")
    assert _nyilvanos(sz) == []
    sz.kliens(sz.jovahagyo).post(f"/api/rendezvenyek/{rid}/jovahagyas")
    [e] = _nyilvanos(sz)
    assert e["id"] == rid and e["elmarad"] is False
    assert e["egyseg"] == {"id": sz.ttk.id, "nev": "Informatikai Intézet", "kar": "Műszaki Informatikai Kar"}


def test_ac042a_egyetemi_belso_nem_jelenik_meg(sz, rendezveny):
    """AC-042a (REQ-042)."""
    rendezveny("jovahagyott", lathatosag="egyetemi")
    rendezveny("jovahagyott", lathatosag="egysegen_beluli")
    assert _nyilvanos(sz) == []


def test_ac043a_szures_egysegre(sz, rendezveny):
    """AC-043a (REQ-043): három kar rendezvényei, szűrés egyre."""
    rendezveny("jovahagyott", cim="Informatika")
    gtk = sz.kliens(sz.gtk_szervezo)
    rid = gtk.post("/api/rendezvenyek", json={**_adatok(sz.gtk.id), "cim": "Gazdaság"}).json()["id"]
    gtk.post(f"/api/rendezvenyek/{rid}/bekuldes")
    sz.kliens(sz.mas_jovahagyo).post(f"/api/rendezvenyek/{rid}/jovahagyas")
    assert {e["cim"] for e in _nyilvanos(sz)} == {"Informatika", "Gazdaság"}
    assert [e["cim"] for e in _nyilvanos(sz, egyseg=sz.gtk.id)] == ["Gazdaság"]


def test_ac027a_lemondott_elmarad_jelolessel(sz, rendezveny):
    """AC-027a (REQ-027)."""
    rid = rendezveny("jovahagyott")
    sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/lemondas")
    assert _nyilvanos(sz)[0]["elmarad"] is True


def test_req027_jovahagyas_elott_lemondott_nem_jelenik_meg(sz, rendezveny):
    rendezveny("lemondott")
    assert _nyilvanos(sz) == []


def test_nfr03_nincs_szemelyes_adat(sz, rendezveny):
    """NFR-03: a felelős neve és e-mail-címe, a megjegyzés és az igények nem kerülnek a válaszba."""
    rid = rendezveny(megjegyzes="Belső: a dékán 10:15-kor érkezik")
    k = sz.kliens(sz.szervezo)
    k.post(
        f"/api/rendezvenyek/{rid}/igenyek",
        json={"tipus": "egyeb", "leiras": "Virág", "felelos_nev": "Titkos Teréz", "hatarido": "2027-05-01"},
    )
    k.post(f"/api/rendezvenyek/{rid}/bekuldes")
    sz.kliens(sz.jovahagyo).post(f"/api/rendezvenyek/{rid}/jovahagyas")
    szoveg = json.dumps(_nyilvanos(sz), ensure_ascii=False)
    for tilos in ("Szervező Szilvia", "szervezo@teszt.hu", "Titkos Teréz", "dékán", "Jóváhagyó János"):
        assert tilos not in szoveg
    assert set(_nyilvanos(sz)[0]) == {
        "id",
        "cim",
        "leiras",
        "kezdes",
        "befejezes",
        "helyszin",
        "egyseg",
        "tipus",
        "elmarad",
    }


def test_ac004a_nyilvanos_api_idozonaval(sz, rendezveny):
    """AC-004a (REQ-004) a nyilvános API-ban."""
    rendezveny("jovahagyott", kezdes="2027-03-28T10:00:00+02:00", befejezes="2027-03-28T12:00:00+02:00")
    assert _nyilvanos(sz)[0]["kezdes"] == "2027-03-28T10:00:00+02:00"


def test_idoablak_es_rendezes(sz, rendezveny):
    rendezveny(
        "jovahagyott", cim="Később", kezdes="2027-06-01T10:00:00+02:00", befejezes="2027-06-01T11:00:00+02:00"
    )
    rendezveny("jovahagyott", cim="Korábban")
    assert [e["cim"] for e in _nyilvanos(sz)] == ["Korábban", "Később"]
    assert [e["cim"] for e in _nyilvanos(sz, ig="2027-05-31T00:00:00+02:00")] == ["Korábban"]


def test_nfr04_a_nyilvanos_api_csak_olvashato(sz):
    assert sz.kliens(None).post(URL, json={}).status_code == 405


def _adatok(egyseg_id):
    from tests.conftest import adatok

    return adatok(egyseg_id)


def test_req043_szures_rendezvenytipusra(sz, rendezveny):
    """REQ-043 (K-08 döntése): szűrés típusra is."""
    rendezveny("jovahagyott", cim="Előadás-típusú")
    rendezveny("jovahagyott", cim="Nyílt nap-típusú", tipus_id=sz.nyilt_nap.id)
    assert [e["cim"] for e in _nyilvanos(sz, tipus=sz.nyilt_nap.id)] == ["Nyílt nap-típusú"]
    assert _nyilvanos(sz, tipus=sz.nyilt_nap.id)[0]["tipus"] == {"id": sz.nyilt_nap.id, "nev": "Nyílt nap"}


def test_req006_tipuslista_nyilvanos(sz):
    r = sz.kliens(None).get("/api/public/tipusok")
    assert r.status_code == 200 and [t["nev"] for t in r.json()] == ["Előadás", "Nyílt nap"]
