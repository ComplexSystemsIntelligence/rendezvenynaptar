"""Bejelentkezés az egyetemi azonosítási szolgáltatóval: OpenID Connect, kódcsere PKCE-vel (ADR-0003).

Folyamat: /api/auth/bejelentkezes → átirányítás a szolgáltatóhoz (state, nonce, PKCE S256) →
/api/auth/visszahivas → kódcsere, az azonosító token ellenőrzése (Authlib) → felhasználó az e-mail-cím
alapján → saját, rövid élettartamú munkamenet HttpOnly sütiben. A szolgáltató tokenjét nem tároljuk."""

from urllib.parse import urlsplit

from authlib.integrations.starlette_client import OAuth, OAuthError
from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select

from app.azonositas import SUTI, munkamenet_suti
from app.config import beallitasok
from app.db import DB
from app.hibak import Problema
from app.modulok.jogosultsag.models import Felhasznalo

oauth = OAuth()
router = APIRouter(prefix="/api/auth", tags=["jogosultság"])


def regisztral() -> None:
    b = beallitasok()
    assert b.oidc_kiado, "a beállítások ellenőrzése (config.py) garantálja"  # típusszűkítés a mypy-nak
    if "egyetem" not in oauth._clients:  # noqa: SLF001 – az Authlib nem ad nyilvános lekérdezést
        oauth.register(
            "egyetem",
            server_metadata_url=f"{b.oidc_kiado.rstrip('/')}/.well-known/openid-configuration",
            client_id=b.oidc_kliens,
            client_secret=b.oidc_titok,
            client_kwargs={"scope": "openid email profile", "code_challenge_method": "S256"},
        )


def biztonsagos_vissza(cel: str) -> str:
    """A bejelentkezés utáni visszatérés csak a saját oldal egy útvonalára mehet (nyitott átirányítás ellen,
    OWASP A01). A böngészők a fordított perjelet perjelnek veszik, így a „/\\pelda.hu” idegen oldalra
    vinne; a vezérlőkarakter és a séma is tilos."""
    if (
        not cel.startswith("/")
        or cel.startswith("//")
        or "\\" in cel
        or any(ord(k) < 0x20 or ord(k) == 0x7F for k in cel)
        or urlsplit(cel).scheme
        or urlsplit(cel).netloc
    ):
        return "/"
    return cel


@router.get(
    "/bejelentkezes",
    operation_id="bejelentkezes",
    status_code=302,
    responses={302: {"description": "átirányítás az egyetemi bejelentkezésre"}},
)
async def bejelentkezes(request: Request, vissza: str = "/rendezvenyek"):
    """REQ-050, AC-050a: az egyetemi bejelentkezésre irányít; utána a `vissza` útvonalra tér vissza."""
    request.session["vissza"] = biztonsagos_vissza(vissza)
    return await oauth.egyetem.authorize_redirect(request, str(request.url_for("visszahivas")))


@router.get(
    "/visszahivas",
    operation_id="visszahivas",
    status_code=302,
    responses={
        302: {"description": "sikeres bejelentkezés, átirányítás"},
        401: {"description": "sikertelen"},
    },
)
async def visszahivas(request: Request, s: DB):
    try:
        token = await oauth.egyetem.authorize_access_token(request)
    except OAuthError as e:
        raise Problema(401, "A bejelentkezés nem sikerült.") from e
    adatok = token.get("userinfo") or {}
    email = str(adatok.get("email", "")).lower()
    if not email or adatok.get("email_verified") is False:
        raise Problema(401, "Az azonosítási szolgáltató nem adott ellenőrzött e-mail-címet.")
    f = s.scalar(select(Felhasznalo).where(Felhasznalo.email == email))
    if f is None:
        f = Felhasznalo(nev=adatok.get("name") or email, email=email)
        s.add(f)
    elif f.nev == f.email and adatok.get(
        "name"
    ):  # előzetesen felvett felhasználó (REQ-051): a neve most derül ki
        f.nev = adatok["name"]
    s.flush()
    v = RedirectResponse(request.session.pop("vissza", "/"), status_code=302)
    v.set_cookie(
        SUTI, munkamenet_suti(f.id), httponly=True, secure=beallitasok().env == "eles", samesite="lax"
    )
    return v


@router.post("/kijelentkezes", operation_id="kijelentkezes", status_code=204)
def kijelentkezes():
    from fastapi import Response

    v = Response(status_code=204)
    v.delete_cookie(SUTI)
    return v
