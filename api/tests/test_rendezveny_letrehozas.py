"""4. lépés: rendezvény létrehozása (REQ-001, REQ-002, NFR-04)."""

from tests.conftest import adatok


def test_req001_piszkozat_letrejon_minden_adattal(sz):
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(sz.ttk.id, kiemelt=True))
    assert r.status_code == 201
    j = r.json()
    assert j["allapot"] == "piszkozat"
    assert j["felelosok"] == [{"nev": "Szervező Szilvia", "email": "szervezo@teszt.hu"}]
    assert j["igenyek"] == [] and j["mediaigenyek"] == [] and j["figyelmeztetesek"] == []


def test_ac001a_felelos_nelkul_nem_menti_es_megnevezi(sz):
    """AC-001a (REQ-001, REQ-002)."""
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(sz.ttk.id, felelosok=[]))
    assert r.status_code == 422
    assert r.headers["content-type"].startswith("application/problem+json")
    assert {"mezo": "felelosok", "uzenet": "legalább egy elem kell"} in r.json()["hibak"]


def test_req002_minden_hianyzo_kotelezo_mezot_megnevez(sz):
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json={"cim": "Csak cím"})
    hianyzo = {h["mezo"] for h in r.json()["hibak"] if h["uzenet"] == "kötelező mező"}
    assert hianyzo == {"kezdes", "befejezes", "helyszin", "egyseg_id", "tipus_id", "lathatosag", "felelosok"}


def test_req002_ures_cim_hibas(sz):
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(sz.ttk.id, cim=""))
    assert r.status_code == 422 and r.json()["hibak"][0]["mezo"] == "cim"


def test_nfr04_mas_egyseg_szervezoje_nem_hozhat_letre(sz):
    r = sz.kliens(sz.gtk_szervezo).post("/api/rendezvenyek", json=adatok(sz.ttk.id))
    assert r.status_code == 403


def test_nfr04_jovahagyo_nem_szervezo(sz):
    assert sz.kliens(sz.jovahagyo).post("/api/rendezvenyek", json=adatok(sz.ttk.id)).status_code == 403


def test_bejelentkezes_nelkul_401(sz):
    assert sz.kliens(None).post("/api/rendezvenyek", json=adatok(sz.ttk.id)).status_code == 401


def test_ismeretlen_egyseg_422(sz):
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(9999))
    assert r.status_code == 422 and r.json()["hibak"][0]["mezo"] == "egyseg_id"


def test_ismeretlen_mezo_elutasitva(sz):
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(sz.ttk.id, allapot="jovahagyott"))
    assert r.status_code == 422, "a kliens nem állíthatja be az állapotot"


def test_req006_ismeretlen_tipus_422(sz):
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(sz.ttk.id, tipus_id=999))
    assert r.status_code == 422 and r.json()["hibak"][0]["mezo"] == "tipus_id"


def test_req006_tipus_modosithato_piszkozatban(sz):
    k = sz.kliens(sz.szervezo)
    rid = k.post("/api/rendezvenyek", json=adatok(sz.ttk.id)).json()["id"]
    assert (
        k.patch(f"/api/rendezvenyek/{rid}", json={"tipus_id": sz.nyilt_nap.id}).json()["tipus_id"]
        == sz.nyilt_nap.id
    )
