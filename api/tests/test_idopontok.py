"""5. lépés: időpontok érvényessége és időzóna (REQ-003, REQ-004)."""

from tests.conftest import adatok


def test_ac003a_azonos_kezdes_es_befejezes_hiba(sz):
    """AC-003a (REQ-003)."""
    r = sz.kliens(sz.szervezo).post(
        "/api/rendezvenyek",
        json=adatok(sz.ttk.id, befejezes="2027-05-10T10:00:00+02:00"),
    )
    assert r.status_code == 422
    assert "később" in r.json()["hibak"][0]["uzenet"]


def test_req003_korabbi_befejezes_hiba(sz):
    r = sz.kliens(sz.szervezo).post(
        "/api/rendezvenyek", json=adatok(sz.ttk.id, befejezes="2027-05-10T09:00:00+02:00")
    )
    assert r.status_code == 422


def test_req003_modositasnal_a_meglevo_kezdeshez_merve(sz, rendezveny):
    rid = rendezveny()
    r = sz.kliens(sz.szervezo).patch(
        f"/api/rendezvenyek/{rid}", json={"befejezes": "2027-05-10T08:00:00+02:00"}
    )
    assert r.status_code == 422


def test_req004_idozona_nelkuli_idopont_elutasitva(sz):
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(sz.ttk.id, kezdes="2027-05-10T10:00:00"))
    assert r.status_code == 422
    assert r.json()["hibak"][0] == {"mezo": "kezdes", "uzenet": "az időpontnak időzónát is tartalmaznia kell"}


def test_req004_utc_bemenet_budapesti_kimenet(sz):
    r = sz.kliens(sz.szervezo).post(
        "/api/rendezvenyek",
        json=adatok(sz.ttk.id, kezdes="2027-01-15T09:00:00Z", befejezes="2027-01-15T11:00:00Z"),
    )
    assert r.json()["kezdes"] == "2027-01-15T10:00:00+01:00"


def test_ac004a_idoszamitas_valtas_napja(sz):
    """AC-004a: 2027. március 28-án 02:00-kor áll át az óra; a 10:00-s kezdés már nyári idő (+02:00)."""
    r = sz.kliens(sz.szervezo).post(
        "/api/rendezvenyek",
        json=adatok(sz.ttk.id, kezdes="2027-03-28T10:00:00+02:00", befejezes="2027-03-28T12:00:00+02:00"),
    )
    assert r.status_code == 201
    rid = r.json()["id"]
    assert (
        sz.kliens(sz.szervezo).get(f"/api/rendezvenyek/{rid}").json()["kezdes"] == "2027-03-28T10:00:00+02:00"
    )
