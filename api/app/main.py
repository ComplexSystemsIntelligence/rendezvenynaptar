"""Az alkalmazás összeállítása. Indítás: `uv run uvicorn app.main:app --reload`."""

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from app import hibak
from app.azonositas import fejlesztoi_router
from app.config import beallitasok
from app.korlat import NyilvanosKorlat
from app.modulok.igenyek.routes import router as igenyek
from app.modulok.jogosultsag.routes import router as jogosultsag
from app.modulok.jogosultsag.szerepkorok import router as szerepkorok
from app.modulok.jovahagyas.routes import router as jovahagyas
from app.modulok.kozzetetel.routes import router as kozzetetel
from app.modulok.rendezvenyek.routes import router as rendezvenyek


def letrehoz() -> FastAPI:
    b = beallitasok()  # érvénytelen vagy veszélyes beállításnál itt leáll (ADR-0003)
    app = FastAPI(title="Rendezvénynaptár API", version="0.1.0")
    hibak.bekot(app)

    @app.get("/api/health", include_in_schema=False)
    def health():
        return {"allapot": "rendben", "env": b.env}

    app.include_router(kozzetetel)
    app.include_router(jogosultsag)
    app.include_router(szerepkorok)
    app.include_router(rendezvenyek)
    app.include_router(jovahagyas)
    app.include_router(igenyek)
    if b.auth_mode == "fejlesztoi":
        app.include_router(fejlesztoi_router)
    else:
        from app import oidc

        oidc.regisztral()
        app.include_router(oidc.router)
    # Middleware-ek (a később hozzáadott fut kívül): korlát → CORS → munkamenet az OIDC-állapothoz
    app.add_middleware(
        SessionMiddleware,
        secret_key=b.secret_key,
        session_cookie="rn_oidc",
        max_age=600,
        same_site="lax",
        https_only=b.env == "eles",
    )
    if b.cors_eredetek:  # a beágyazott naptár (widget) csak olvas: GET a nyilvános API-n
        app.add_middleware(
            CORSMiddleware,
            allow_origins=list(b.cors_eredetek),
            allow_methods=["GET"],
            allow_credentials=False,
        )
    app.add_middleware(NyilvanosKorlat, perc=b.nyilvanos_korlat_perc)
    return app


app = letrehoz()
