"""Szerepkörök kiosztása és visszavonása (REQ-051).

Közös karbantartás mellett (ADR-0006) a szerepkör az egységtagságot jelöli: az egység tagja látja
az egységen belüli rendezvényeket, a kommunikációs szerepkör pedig a médiaigények feladatlistáját."""


def test_ac051a_kiosztott_tag_latja_az_egysegen_beluli_rendezvenyt(sz, rendezveny):
    """AC-051a (REQ-051), az ADR-0006 szerint átfogalmazva."""
    rid = rendezveny(lathatosag="egysegen_beluli")
    assert sz.kliens(sz.munkatars).get(f"/api/rendezvenyek/{rid}").status_code == 404
    r = sz.kliens(sz.egysegazda).post(
        f"/api/egysegek/{sz.ttk.id}/szerepkorok",
        json={"felhasznalo_email": "munkatars@teszt.hu", "szerep": "szervezo"},
    )
    assert r.status_code == 201 and r.json()["szerep"] == "szervezo"
    assert sz.kliens(sz.munkatars).get(f"/api/rendezvenyek/{rid}").status_code == 200


def test_jovahagyo_szerepkor_megszunt(sz):
    r = sz.kliens(sz.egysegazda).post(
        f"/api/egysegek/{sz.ttk.id}/szerepkorok",
        json={"felhasznalo_email": "munkatars@teszt.hu", "szerep": "jovahagyo"},
    )
    assert r.status_code == 422


def test_req051_csak_a_sajat_egyseg_gazdaja(sz):
    for ki, egyseg in ((sz.egysegazda, sz.gtk), (sz.szervezo, sz.ttk)):
        r = sz.kliens(ki).post(
            f"/api/egysegek/{egyseg.id}/szerepkorok",
            json={"felhasznalo_email": "munkatars@teszt.hu", "szerep": "szervezo"},
        )
        assert r.status_code == 403


def test_req051_ismeretlen_felhasznalo_elozetesen_felveheto(sz):
    r = sz.kliens(sz.egysegazda).post(
        f"/api/egysegek/{sz.ttk.id}/szerepkorok",
        json={"felhasznalo_email": "Uj.Kolléga@Teszt.hu", "szerep": "szervezo"},
    )
    assert r.status_code == 201


def test_req051_ismetelt_kiosztas_idempotens(sz):
    k = sz.kliens(sz.egysegazda)
    torzs = {"felhasznalo_email": "munkatars@teszt.hu", "szerep": "szervezo"}
    assert (
        k.post(f"/api/egysegek/{sz.ttk.id}/szerepkorok", json=torzs).json()["id"]
        == k.post(f"/api/egysegek/{sz.ttk.id}/szerepkorok", json=torzs).json()["id"]
    )


def test_req051_visszavonas(sz, rendezveny):
    k = sz.kliens(sz.egysegazda)
    szid = k.post(
        f"/api/egysegek/{sz.ttk.id}/szerepkorok",
        json={"felhasznalo_email": "munkatars@teszt.hu", "szerep": "szervezo"},
    ).json()["id"]
    assert k.delete(f"/api/egysegek/{sz.ttk.id}/szerepkorok/{szid}").status_code == 204
    rid = rendezveny(lathatosag="egysegen_beluli")
    assert sz.kliens(sz.munkatars).get(f"/api/rendezvenyek/{rid}").status_code == 404


def test_req051_mas_egyseg_szerepkore_nem_vonhato_vissza(sz):
    gtk_szerepkor = sz.gtk_szervezo.szerepkorok[0].id
    r = sz.kliens(sz.egysegazda).delete(f"/api/egysegek/{sz.ttk.id}/szerepkorok/{gtk_szerepkor}")
    assert r.status_code == 404


def test_sajat_egysegazdai_szerepkor_nem_vonhato_vissza(sz):
    sajat = sz.egysegazda.szerepkorok[0].id
    r = sz.kliens(sz.egysegazda).delete(f"/api/egysegek/{sz.ttk.id}/szerepkorok/{sajat}")
    assert r.status_code == 409


def test_ismeretlen_egyseg_404(sz):
    r = sz.kliens(sz.egysegazda).post(
        "/api/egysegek/9999/szerepkorok", json={"felhasznalo_email": "a@teszt.hu", "szerep": "szervezo"}
    )
    assert r.status_code == 404
