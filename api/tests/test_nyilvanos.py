"""Nyilvános lista személyes adat nélkül; szűrés egységre, témára, campusra (REQ-040…043, REQ-206, NFR-03)."""

import json

URL = "/api/public/events"
IDOABLAK = {"tol": "2027-01-01T00:00:00+01:00", "ig": "2027-12-31T00:00:00+01:00"}


def _nyilvanos(sz, **params):
    r = sz.kliens(None).get(URL, params={**IDOABLAK, **params})
    assert r.status_code == 200
    return r.json()


def test_ac040a_kozzetetel_utan_megjelenik(sz, rendezveny):
    """AC-040a (REQ-040, REQ-041), az ADR-0006 szerint: közzététel után, jóváhagyás nélkül."""
    rid = rendezveny()
    assert _nyilvanos(sz) == []
    sz.kliens(sz.munkatars).post(f"/api/rendezvenyek/{rid}/kozzetetel")
    [e] = _nyilvanos(sz)
    assert e["id"] == rid and e["elmarad"] is False
    assert e["egyseg"] == {"id": sz.ttk.id, "nev": "Informatikai Intézet", "kar": "Műszaki Informatikai Kar"}


def test_ac042a_egyetemi_belso_nem_jelenik_meg(sz, rendezveny):
    """AC-042a (REQ-042)."""
    rendezveny("kozzetett", lathatosag="egyetemi")
    rendezveny("kozzetett", lathatosag="egysegen_beluli")
    assert _nyilvanos(sz) == []


def test_ac043a_szures_egysegre(sz, rendezveny):
    """AC-043a (REQ-043): három kar rendezvényei, szűrés egyre."""
    rendezveny("kozzetett", cim="Informatika")
    gtk = sz.kliens(sz.gtk_szervezo)
    rid = gtk.post("/api/rendezvenyek", json={**_adatok(sz.gtk.id), "cim": "Gazdaság"}).json()["id"]
    gtk.post(f"/api/rendezvenyek/{rid}/kozzetetel")
    assert {e["cim"] for e in _nyilvanos(sz)} == {"Informatika", "Gazdaság"}
    assert [e["cim"] for e in _nyilvanos(sz, egyseg=sz.gtk.id)] == ["Gazdaság"]


def test_ac027a_lemondott_elmarad_jelolessel(sz, rendezveny):
    """AC-027a (REQ-027)."""
    rid = rendezveny("kozzetett")
    sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/lemondas")
    assert _nyilvanos(sz)[0]["elmarad"] is True


def test_req027_kozzetetel_elott_lemondott_nem_jelenik_meg(sz, rendezveny):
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
    k.post(f"/api/rendezvenyek/{rid}/kozzetetel")
    szoveg = json.dumps(_nyilvanos(sz), ensure_ascii=False)
    for tilos in ("Szervező Szilvia", "szervezo@teszt.hu", "Titkos Teréz", "dékán"):
        assert tilos not in szoveg
    assert set(_nyilvanos(sz)[0]) == {
        "id",
        "cim",
        "leiras",
        "kezdes",
        "befejezes",
        "helyszin",
        "egyseg",
        "temak",
        "campusok",
        "elmarad",
    }


def test_ac004a_nyilvanos_api_idozonaval(sz, rendezveny):
    """AC-004a (REQ-004) a nyilvános API-ban."""
    rendezveny("kozzetett", kezdes="2027-03-28T10:00:00+02:00", befejezes="2027-03-28T12:00:00+02:00")
    assert _nyilvanos(sz)[0]["kezdes"] == "2027-03-28T10:00:00+02:00"


def test_idoablak_es_rendezes(sz, rendezveny):
    rendezveny(
        "kozzetett", cim="Később", kezdes="2027-06-01T10:00:00+02:00", befejezes="2027-06-01T11:00:00+02:00"
    )
    rendezveny("kozzetett", cim="Korábban")
    assert [e["cim"] for e in _nyilvanos(sz)] == ["Korábban", "Később"]
    assert [e["cim"] for e in _nyilvanos(sz, ig="2027-05-31T00:00:00+02:00")] == ["Korábban"]


def test_nfr04_a_nyilvanos_api_csak_olvashato(sz):
    assert sz.kliens(None).post(URL, json={}).status_code == 405


def _adatok(egyseg_id):
    from tests.conftest import adatok

    return adatok(egyseg_id)


def test_ac206a_szures_temara(sz, rendezveny):
    """AC-206a (REQ-206): Kultúra+Sport és Tudomány; Sportra szűrve csak az első."""
    rendezveny("kozzetett", cim="Egyetemi futás", tema_idk=[sz.tema["Kultúra"].id, sz.tema["Sport"].id])
    rendezveny("kozzetett", cim="Kutatók éjszakája", tema_idk=[sz.tema["Tudomány"].id])
    assert [e["cim"] for e in _nyilvanos(sz, tema=sz.tema["Sport"].id)] == ["Egyetemi futás"]
    assert {t["nev"] for t in _nyilvanos(sz, tema=sz.tema["Sport"].id)[0]["temak"]} == {"Kultúra", "Sport"}


def test_req206_tobb_ertek_eseten_barmelyik_egyezese_eleg(sz, rendezveny):
    rendezveny("kozzetett", cim="A", tema_idk=[sz.tema["Sport"].id])
    rendezveny("kozzetett", cim="B", tema_idk=[sz.tema["Tudomány"].id])
    rendezveny("kozzetett", cim="C", tema_idk=[sz.tema["Kultúra"].id])
    talalat = _nyilvanos(sz, tema=[sz.tema["Sport"].id, sz.tema["Tudomány"].id])
    assert sorted(e["cim"] for e in talalat) == ["A", "B"]


def test_req206_szures_campusra_es_egyutt_a_temaval(sz, rendezveny):
    rendezveny(
        "kozzetett", cim="Ajkai sport", campus_idk=[sz.campus["Ajka"].id], tema_idk=[sz.tema["Sport"].id]
    )
    rendezveny("kozzetett", cim="Ajkai tudomány", campus_idk=[sz.campus["Ajka"].id])
    rendezveny("kozzetett", cim="Veszprémi sport", tema_idk=[sz.tema["Sport"].id])
    assert sorted(e["cim"] for e in _nyilvanos(sz, campus=sz.campus["Ajka"].id)) == [
        "Ajkai sport",
        "Ajkai tudomány",
    ]
    talalat = _nyilvanos(sz, campus=sz.campus["Ajka"].id, tema=sz.tema["Sport"].id)
    assert [e["cim"] for e in talalat] == ["Ajkai sport"], "különböző szempontok között ÉS kapcsolat"


def test_req206_tobb_campusos_rendezveny_egyszer_jelenik_meg(sz, rendezveny):
    rendezveny("kozzetett", campus_idk=[sz.campus["Ajka"].id, sz.campus["Veszprém"].id])
    assert len(_nyilvanos(sz, campus=[sz.campus["Ajka"].id, sz.campus["Veszprém"].id])) == 1


def test_req204_req205_cimkelistak_nyilvanosak(sz):
    latogato = sz.kliens(None)
    assert [t["nev"] for t in latogato.get("/api/public/temak").json()] == [
        "Egyetemi élet",
        "Fenntarthatóság",
        "Kultúra",
        "Sport",
        "Tudomány",
    ]
    assert [c["nev"] for c in latogato.get("/api/public/campusok").json()] == [
        "Ajka",
        "Nagykanizsa",
        "Veszprém",
        "Zalaegerszeg",
    ]
    assert latogato.get("/api/public/tipusok").status_code == 404
