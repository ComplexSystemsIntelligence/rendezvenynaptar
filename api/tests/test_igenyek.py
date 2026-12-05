"""Szervezési igények (REQ-010); közös karbantartás mellett bárki rögzítheti (ADR-0006)."""


def _igeny(**fel):
    alap = {
        "tipus": "technika",
        "leiras": "Projektor és két mikrofon",
        "felelos_nev": "Technikus Tamás",
        "hatarido": "2027-05-03",
    }
    alap.update(fel)
    return alap


def test_ac010a_ket_igeny_megjelenik_az_adatlapon(sz, rendezveny):
    """AC-010a (REQ-010)."""
    rid = rendezveny()
    k = sz.kliens(sz.szervezo)
    assert k.post(f"/api/rendezvenyek/{rid}/igenyek", json=_igeny()).status_code == 201
    assert (
        k.post(
            f"/api/rendezvenyek/{rid}/igenyek", json=_igeny(tipus="ellatas", leiras="Kávé 40 főre")
        ).status_code
        == 201
    )
    igenyek = k.get(f"/api/rendezvenyek/{rid}").json()["igenyek"]
    assert [(i["tipus"], i["felelos_nev"], i["hatarido"]) for i in igenyek] == [
        ("technika", "Technikus Tamás", "2027-05-03"),
        ("ellatas", "Technikus Tamás", "2027-05-03"),
    ]


def test_req010_hianyzo_felelos_es_hibas_datum(sz, rendezveny):
    rid = rendezveny()
    r = sz.kliens(sz.szervezo).post(
        f"/api/rendezvenyek/{rid}/igenyek", json=_igeny(felelos_nev="", hatarido="május 3.")
    )
    assert r.status_code == 422
    assert {h["mezo"] for h in r.json()["hibak"]} == {"felelos_nev", "hatarido"}


def test_req010_lemondott_rendezvenyhez_nem_veheto_fel(sz, rendezveny):
    rid = rendezveny("lemondott")
    assert sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/igenyek", json=_igeny()).status_code == 409


def test_req201_kozzetetthez_mas_egyseg_munkatarsa_is_felveheti(sz, rendezveny):
    rid = rendezveny("kozzetett")
    assert (
        sz.kliens(sz.gtk_szervezo).post(f"/api/rendezvenyek/{rid}/igenyek", json=_igeny()).status_code == 201
    )


def test_k13_egysegen_belulihez_barki_felvehet_igenyt(sz, rendezveny):
    rid = rendezveny(lathatosag="egysegen_beluli")
    assert sz.kliens(sz.munkatars).post(f"/api/rendezvenyek/{rid}/igenyek", json=_igeny()).status_code == 201


def test_nem_letezo_rendezvenyhez_404(sz):
    assert sz.kliens(sz.munkatars).post("/api/rendezvenyek/9999/igenyek", json=_igeny()).status_code == 404
