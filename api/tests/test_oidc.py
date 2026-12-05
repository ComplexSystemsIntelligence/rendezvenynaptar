"""REQ-050, AC-050a/b: bejelentkezés OpenID Connecttel (ADR-0003, SPEC 002). A szolgáltatót helyettesítjük."""

import pytest
from authlib.integrations.starlette_client import OAuthError
from fastapi.responses import RedirectResponse
from fastapi.testclient import TestClient

from app import oidc
from tests.conftest import OIDC_ENV


@pytest.fixture
def kliens_oidc(uj_app, monkeypatch, sz):
    app = uj_app(**OIDC_ENV)
    monkeypatch.setattr(
        oidc.oauth.egyetem, "authorize_redirect", lambda req, cel: _redirect(cel), raising=False
    )
    return TestClient(app, follow_redirects=False)


async def _redirect(cel):
    return RedirectResponse(f"https://sso.pelda.hu/auth?redirect_uri={cel}&code_challenge_method=S256", 302)


def _szolgaltato(monkeypatch, userinfo=None, hiba=False):
    async def token(req):
        if hiba:
            raise OAuthError("access_denied")
        return {"userinfo": userinfo}

    monkeypatch.setattr(oidc.oauth.egyetem, "authorize_access_token", token, raising=False)


def test_ac050a_atiranyit_a_szolgaltatohoz(kliens_oidc):
    r = kliens_oidc.get("/api/auth/bejelentkezes")
    assert r.status_code == 302 and r.headers["location"].startswith("https://sso.pelda.hu/auth")
    assert "code_challenge_method=S256" in r.headers["location"]


def test_req050_visszahivas_munkamenetet_ad_es_letezo_felhasznalot_koti(kliens_oidc, monkeypatch, sz):
    _szolgaltato(
        monkeypatch, {"email": "Jovahagyo@teszt.hu", "email_verified": True, "name": "Jóváhagyó János"}
    )
    kliens_oidc.get("/api/auth/bejelentkezes", params={"vissza": "/jovahagyas"})
    r = kliens_oidc.get("/api/auth/visszahivas")
    assert r.status_code == 302 and r.headers["location"] == "/jovahagyas"
    assert "httponly" in r.headers["set-cookie"].lower()
    me = kliens_oidc.get("/api/me").json()
    assert me["email"] == "jovahagyo@teszt.hu" and me["szerepkorok"][0]["szerep"] == "jovahagyo"


def test_ac050b_ellenorizetlen_email_401(kliens_oidc, monkeypatch):
    _szolgaltato(monkeypatch, {"email": "valaki@teszt.hu", "email_verified": False})
    assert kliens_oidc.get("/api/auth/visszahivas").status_code == 401


def test_szolgaltatoi_hiba_401(kliens_oidc, monkeypatch):
    _szolgaltato(monkeypatch, hiba=True)
    assert kliens_oidc.get("/api/auth/visszahivas").status_code == 401


def test_nyitott_atiranyitas_ellen(kliens_oidc, monkeypatch):
    """A `vissza` csak helyi útvonal lehet – a //tamado.pelda nem."""
    _szolgaltato(monkeypatch, {"email": "uj@teszt.hu", "email_verified": True, "name": "Új Ügyintéző"})
    kliens_oidc.get("/api/auth/bejelentkezes", params={"vissza": "//tamado.pelda"})
    assert kliens_oidc.get("/api/auth/visszahivas").headers["location"] == "/"


def test_kijelentkezes(kliens_oidc):
    r = kliens_oidc.post("/api/auth/kijelentkezes")
    assert r.status_code == 204 and "rn_session=" in r.headers["set-cookie"]
