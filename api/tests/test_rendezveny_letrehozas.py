"""Rendezvény létrehozása (REQ-001, REQ-002, REQ-201, REQ-204, REQ-205)."""

from tests.conftest import adatok


def test_req001_piszkozat_letrejon_minden_adattal(sz):
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(sz.ttk.id, kiemelt=True))
    assert r.status_code == 201
    j = r.json()
    assert j["allapot"] == "piszkozat"
    assert j["felelosok"] == [{"nev": "Szervező Szilvia", "email": "szervezo@teszt.hu"}]
    assert j["igenyek"] == [] and j["mediaigenyek"] == [] and j["figyelmeztetesek"] == []
    assert j["dokumentumok"] == []
    assert j["temak"] == [{"id": 4, "nev": "Tudomány"}] and j["campusok"] == [{"id": 1, "nev": "Veszprém"}]


def test_ac201a_szerepkor_nelkuli_munkatars_barmely_egyseg_neveben(sz):
    """AC-201a (REQ-201)."""
    r = sz.kliens(sz.munkatars).post("/api/rendezvenyek", json=adatok(sz.gtk.id))
    assert r.status_code == 201 and r.json()["egyseg_id"] == sz.gtk.id


def test_ac001a_felelos_nelkul_nem_menti_es_megnevezi(sz):
    """AC-001a (REQ-001, REQ-002)."""
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(sz.ttk.id, felelosok=[]))
    assert r.status_code == 422
    assert r.headers["content-type"].startswith("application/problem+json")
    assert {"mezo": "felelosok", "uzenet": "legalább egy elem kell"} in r.json()["hibak"]


def test_req002_minden_hianyzo_kotelezo_mezot_megnevez(sz):
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json={"cim": "Csak cím"})
    hianyzo = {h["mezo"] for h in r.json()["hibak"] if h["uzenet"] == "kötelező mező"}
    assert hianyzo == {
        "kezdes",
        "befejezes",
        "helyszin",
        "egyseg_id",
        "tema_idk",
        "campus_idk",
        "lathatosag",
        "felelosok",
    }


def test_ac204a_tema_nelkul_nem_menti(sz):
    """AC-204a (REQ-204)."""
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(sz.ttk.id, tema_idk=[]))
    assert r.status_code == 422
    assert {"mezo": "tema_idk", "uzenet": "legalább egy elem kell"} in r.json()["hibak"]


def test_req205_campus_nelkul_nem_menti(sz):
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(sz.ttk.id, campus_idk=[]))
    assert r.status_code == 422 and r.json()["hibak"][0]["mezo"] == "campus_idk"


def test_req204_req205_tetszoleges_kombinacio(sz):
    temak = [sz.tema["Kultúra"].id, sz.tema["Sport"].id, sz.tema["Fenntarthatóság"].id]
    campusok = [sz.campus["Ajka"].id, sz.campus["Zalaegerszeg"].id]
    j = (
        sz.kliens(sz.munkatars)
        .post("/api/rendezvenyek", json=adatok(sz.ttk.id, tema_idk=temak, campus_idk=campusok))
        .json()
    )
    assert {t["nev"] for t in j["temak"]} == {"Kultúra", "Sport", "Fenntarthatóság"}
    assert {c["nev"] for c in j["campusok"]} == {"Ajka", "Zalaegerszeg"}


def test_req204_ismeretlen_tema_422(sz):
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(sz.ttk.id, tema_idk=[4, 999]))
    assert r.status_code == 422 and r.json()["hibak"][0]["mezo"] == "tema_idk"


def test_req002_ures_cim_hibas(sz):
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(sz.ttk.id, cim=""))
    assert r.status_code == 422 and r.json()["hibak"][0]["mezo"] == "cim"


def test_bejelentkezes_nelkul_401(sz):
    assert sz.kliens(None).post("/api/rendezvenyek", json=adatok(sz.ttk.id)).status_code == 401


def test_ismeretlen_egyseg_422(sz):
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(9999))
    assert r.status_code == 422 and r.json()["hibak"][0]["mezo"] == "egyseg_id"


def test_ismeretlen_mezo_elutasitva(sz):
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(sz.ttk.id, allapot="kozzetett"))
    assert r.status_code == 422, "a kliens nem állíthatja be az állapotot"


def test_regi_tipus_mezo_elutasitva(sz):
    """REQ-006 megszűnt (SPEC 003): a régi kliens hibát kap, nem csendes adatvesztést."""
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(sz.ttk.id, tipus_id=1))
    assert r.status_code == 422
