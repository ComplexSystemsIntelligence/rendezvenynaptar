"""3. lépés: fejlesztői azonosítás és /api/me (ADR-0003, NFR-04, REQ-050)."""

import pytest

from app.config import Beallitasok, KonfiguraciosHiba


def test_bejelentkezes_nelkul_401(kliens, sz):
    r = kliens.get("/api/me")
    assert r.status_code == 401
    assert r.headers["content-type"].startswith("application/problem+json")


def test_me_a_szerepkorokkel(sz):
    r = sz.kliens(sz.szervezo).get("/api/me")
    assert r.status_code == 200
    adat = r.json()
    assert adat["email"] == "szervezo@teszt.hu"
    assert adat["szerepkorok"] == [{"id": 1, "egyseg_id": sz.ttk.id, "szerep": "szervezo"}]


def test_hamisitott_suti_nem_ervenyes(kliens, sz):
    kliens.cookies.set("rn_session", "eyJmIjoxfQ.hamis.alairas")
    assert kliens.get("/api/me").status_code == 401


def test_ismeretlen_tesztfelhasznalo(kliens, sz):
    assert kliens.get("/api/fejlesztoi/bejelentkezes", params={"email": "nincs@teszt.hu"}).status_code == 404


def test_egysegek_listaja(sz):
    r = sz.kliens(sz.munkatars).get("/api/egysegek")
    assert r.status_code == 200
    assert [e["nev"] for e in r.json()][0] == "Gazdaságtudományi Kar Dékáni Hivatal"


@pytest.mark.parametrize("env", ["eles"])
def test_fejlesztoi_mod_elesben_nem_indul(env):
    """ADR-0003: AUTH_MODE=fejlesztoi élesben tilos."""
    b = Beallitasok(env=env, auth_mode="fejlesztoi", database_url="x", secret_key="eles-titok")
    with pytest.raises(KonfiguraciosHiba, match="tilos"):
        b.ellenoriz()


def test_elesben_sajat_titkos_kulcs_kell():
    b = Beallitasok(env="eles", auth_mode="oidc", database_url="x", secret_key="fejlesztoi-titok")
    with pytest.raises(KonfiguraciosHiba):
        b.ellenoriz()


def test_oidc_modban_nincs_fejlesztoi_vegpont(uj_app):
    from fastapi.testclient import TestClient

    from tests.conftest import OIDC_ENV

    k = TestClient(uj_app(**OIDC_ENV))
    assert k.get("/api/fejlesztoi/bejelentkezes", params={"email": "a@b.hu"}).status_code == 404


def test_oidc_mod_beallitasok_nelkul_nem_indul():
    b = Beallitasok(env="teszt", auth_mode="oidc", database_url="x", secret_key="k")
    with pytest.raises(KonfiguraciosHiba, match="OIDC"):
        b.ellenoriz()
