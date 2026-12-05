"""Médiaigények és a kommunikációs feladatlista (REQ-011, REQ-027, REQ-031, REQ-208)."""

import pytest


@pytest.fixture
def mediaigenyes(sz, rendezveny):
    def gyar(allapot="kozzetett", *tipusok):
        rid = rendezveny(allapot)
        k = sz.kliens(sz.munkatars)
        for t in tipusok or ("foto",):
            assert (
                k.post(
                    f"/api/rendezvenyek/{rid}/mediaigenyek",
                    json={"tipus": t, "hatarido": "2027-05-08", "leiras": "Csoportkép"},
                ).status_code
                == 201
            )
        return rid

    return gyar


def _lista(sz, **params):
    return sz.kliens(sz.kommunikacio).get("/api/mediaigenyek", params=params).json()


def test_ac011a_foto_es_sajtokozlemeny_elmentodik(sz, mediaigenyes):
    """AC-011a (REQ-011)."""
    rid = mediaigenyes("piszkozat", "foto", "sajtokozlemeny")
    m = sz.kliens(sz.munkatars).get(f"/api/rendezvenyek/{rid}").json()["mediaigenyek"]
    assert [(x["tipus"], x["hatarido"], x["allapot"]) for x in m] == [
        ("foto", "2027-05-08", "varakozik"),
        ("sajtokozlemeny", "2027-05-08", "varakozik"),
    ]


def test_req011_ismeretlen_mediatipus(sz, rendezveny):
    rid = rendezveny()
    r = sz.kliens(sz.szervezo).post(
        f"/api/rendezvenyek/{rid}/mediaigenyek", json={"tipus": "plakat", "hatarido": "2027-05-08"}
    )
    assert r.status_code == 422 and r.json()["hibak"][0]["mezo"] == "tipus"


def test_ac208a_piszkozat_igenye_azonnal_a_feladatlistan(sz, mediaigenyes):
    """AC-208a (REQ-208): a médiaigény az állapottól függetlenül azonnal a feladatlistára kerül."""
    rid = mediaigenyes("piszkozat")
    assert [(m["rendezveny_id"], m["tipus"]) for m in _lista(sz)] == [(rid, "foto")]


def test_req208_lemondott_rendezveny_igenye_lekerul(sz, mediaigenyes):
    rid = mediaigenyes()
    sz.kliens(sz.munkatars).post(f"/api/rendezvenyek/{rid}/lemondas")
    assert _lista(sz) == []


def test_req030_feladatlista_csak_kommunikacios_munkatarsnak(sz, mediaigenyes):
    mediaigenyes()
    assert sz.kliens(sz.szervezo).get("/api/mediaigenyek").status_code == 403


def test_ac031a_befogadas_es_lezaras(sz, mediaigenyes):
    """AC-031a (REQ-031)."""
    mediaigenyes()
    mid = _lista(sz)[0]["id"]
    k = sz.kliens(sz.kommunikacio)
    assert k.post(f"/api/mediaigenyek/{mid}/befogadas").json()["allapot"] == "befogadva"
    assert k.post(f"/api/mediaigenyek/{mid}/lezaras").json()["allapot"] == "lezarva"
    assert _lista(sz, allapot="lezarva")[0]["id"] == mid


def test_req031_elutasitas_indoklassal(sz, mediaigenyes):
    mediaigenyes()
    mid = _lista(sz)[0]["id"]
    k = sz.kliens(sz.kommunikacio)
    assert k.post(f"/api/mediaigenyek/{mid}/elutasitas").status_code == 422
    r = k.post(f"/api/mediaigenyek/{mid}/elutasitas", json={"indoklas": "Aznap nincs szabad fotós."})
    assert r.json()["allapot"] == "elutasitva" and r.json()["indoklas"] == "Aznap nincs szabad fotós."


def test_req031_varakozo_nem_zarhato_le(sz, mediaigenyes):
    mediaigenyes()
    mid = _lista(sz)[0]["id"]
    assert sz.kliens(sz.kommunikacio).post(f"/api/mediaigenyek/{mid}/lezaras").status_code == 409


def test_ac027a_lemondaskor_a_kommunikacio_ertesul(sz, mediaigenyes, ertesito):
    """AC-027a (REQ-027): lemondás → értesítés a médiaigények kezelőinek."""
    rid = mediaigenyes()
    sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/lemondas")
    assert ertesito.kuldott[-1][0] == ["komm@teszt.hu"]
    assert ertesito.kuldott[-1][1] == "Elmarad: Nyílt nap"


def test_req027_mediaigeny_nelkul_nincs_kommunikacios_ertesites(sz, rendezveny, ertesito):
    rid = rendezveny("kozzetett")
    sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/lemondas")
    assert not [e for e in ertesito.kuldott if e[1].startswith("Elmarad")]
