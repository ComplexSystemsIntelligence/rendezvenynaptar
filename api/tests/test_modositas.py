"""Módosítás közös karbantartás mellett, módosítási naplóval (REQ-202, ADR-0006)."""


def test_req202_barki_modosithatja_a_felelosoket_is(sz, rendezveny):
    rid = rendezveny()
    r = sz.kliens(sz.munkatars).patch(
        f"/api/rendezvenyek/{rid}",
        json={"cim": "Nyílt nap 2027", "felelosok": [{"nev": "Új Felelős", "email": "uj@teszt.hu"}]},
    )
    assert r.status_code == 200
    assert r.json()["cim"] == "Nyílt nap 2027" and r.json()["felelosok"][0]["nev"] == "Új Felelős"
    assert r.json()["modositotta"] == "Munkatárs Mária"


def test_ac202a_kozzetett_mas_altal_modosithato_es_naplozott(sz, rendezveny):
    """AC-202a (REQ-202)."""
    rid = rendezveny("kozzetett")
    r = sz.kliens(sz.gtk_szervezo).patch(f"/api/rendezvenyek/{rid}", json={"helyszin": "Aula"})
    assert r.status_code == 200 and r.json()["helyszin"] == "Aula"
    utolso = sz.kliens(sz.munkatars).get(f"/api/rendezvenyek/{rid}/naplo").json()[-1]
    assert utolso["felhasznalo"] == "GTK Gábor" and utolso["mezok"] == ["helyszin"]
    assert utolso["regi_allapot"] == utolso["uj_allapot"] == "kozzetett"


def test_req202_kozzetett_idopontja_is_modosithato_es_azonnal_latszik(sz, rendezveny):
    rid = rendezveny("kozzetett")
    sz.kliens(sz.munkatars).patch(f"/api/rendezvenyek/{rid}", json={"kezdes": "2027-05-10T09:00:00+02:00"})
    assert (
        sz.kliens(None)
        .get("/api/public/events", params={"tol": "2027-05-01T00:00:00+02:00"})
        .json()[0]["kezdes"]
        == "2027-05-10T09:00:00+02:00"
    )


def test_req202_tobb_mezo_egy_bejegyzesben_abc_rendben(sz, rendezveny):
    rid = rendezveny()
    sz.kliens(sz.munkatars).patch(
        f"/api/rendezvenyek/{rid}", json={"megjegyzes": "Büfé 9-kor.", "campus_idk": [1, 2], "cim": "X"}
    )
    naplo = sz.kliens(sz.munkatars).get(f"/api/rendezvenyek/{rid}/naplo").json()
    assert [n["mezok"] for n in naplo] == [["campus_idk", "cim", "megjegyzes"]]


def test_req202_csak_a_valoban_megvaltozott_mezok_kerulnek_naploba(sz, rendezveny):
    """A felület a teljes űrlapot küldi; a napló ettől még csak a valódi változást mutatja."""
    rid = rendezveny()
    k = sz.kliens(sz.munkatars)
    teljes = {
        k_: v
        for k_, v in k.get(f"/api/rendezvenyek/{rid}").json().items()
        if k_ in {"cim", "kezdes", "befejezes", "helyszin", "egyseg_id", "lathatosag", "kiemelt", "felelosok"}
    }
    k.patch(
        f"/api/rendezvenyek/{rid}", json={**teljes, "helyszin": "Aula", "tema_idk": [4], "campus_idk": [1]}
    )
    assert [n["mezok"] for n in k.get(f"/api/rendezvenyek/{rid}/naplo").json()] == [["helyszin"]]


def test_req202_ures_modositas_nem_kerul_naploba(sz, rendezveny):
    rid = rendezveny()
    assert sz.kliens(sz.munkatars).patch(f"/api/rendezvenyek/{rid}", json={}).status_code == 200
    assert sz.kliens(sz.munkatars).get(f"/api/rendezvenyek/{rid}/naplo").json() == []


def test_lemondott_nem_modosithato(sz, rendezveny):
    rid = rendezveny("lemondott")
    assert (
        sz.kliens(sz.szervezo).patch(f"/api/rendezvenyek/{rid}", json={"helyszin": "Aula"}).status_code == 409
    )


def test_req003_hibas_idopont_modositaskor(sz, rendezveny):
    rid = rendezveny()
    r = sz.kliens(sz.munkatars).patch(
        f"/api/rendezvenyek/{rid}", json={"befejezes": "2027-05-10T09:00:00+02:00"}
    )
    assert r.status_code == 422 and r.json()["hibak"][0]["mezo"] == "befejezes"


def test_k13_mindenki_mindent_szerkeszthet(sz, rendezveny):
    """AC-210a (REQ-210), a K-13 döntése: az egységen belülit is bármely munkatárs szerkesztheti."""
    rid = rendezveny(lathatosag="egysegen_beluli")
    assert sz.kliens(sz.munkatars).patch(f"/api/rendezvenyek/{rid}", json={"cim": "X"}).status_code == 200
    assert sz.kliens(sz.gtk_szervezo).post(f"/api/rendezvenyek/{rid}/kozzetetel").status_code == 200
    assert sz.kliens(None).get("/api/public/events", params={"tol": "2027-05-01T00:00:00+02:00"}).json() == []


def test_req202_tema_valtozasa_naplozott_azonos_tema_nem(sz, rendezveny):
    """A kódlefedettség mutatta meg, hogy a témaváltozás naplózása teszteletlen volt."""
    rid = rendezveny()
    k = sz.kliens(sz.munkatars)
    k.patch(f"/api/rendezvenyek/{rid}", json={"tema_idk": [4]})
    k.patch(f"/api/rendezvenyek/{rid}", json={"tema_idk": [sz.tema["Sport"].id, 4]})
    assert [n["mezok"] for n in k.get(f"/api/rendezvenyek/{rid}/naplo").json()] == [["tema_idk"]]
