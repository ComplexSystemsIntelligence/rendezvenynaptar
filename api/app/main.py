"""Az alkalmazás összeállítása. Indítás: `uv run uvicorn app.main:app --reload`."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from app import hibak, metrika, naplo
from app.azonositas import fejlesztoi_router
from app.config import beallitasok
from app.korlat import NyilvanosKorlat
from app.modulok import allapot
from app.modulok.dokumentumok.routes import router as dokumentumok
from app.modulok.igenyek.routes import router as igenyek
from app.modulok.jogosultsag.routes import router as jogosultsag
from app.modulok.jogosultsag.szerepkorok import router as szerepkorok
from app.modulok.kozzetetel.routes import router as kozzetetel
from app.modulok.munkafolyamat.routes import router as munkafolyamat
from app.modulok.push.routes import router as push
from app.modulok.rendezvenyek.routes import router as rendezvenyek


def letrehoz() -> FastAPI:
    b = beallitasok()  # érvénytelen vagy veszélyes beállításnál itt leáll (ADR-0003)
    naplo.beallit(b.naplo_formatum, b.naplo_szint)
    from mcp.server.transport_security import TransportSecuritySettings

    from app.mcp_szerver import szerver as mcp

    # Távoli MCP-végpont (K-09, REQ-120…122): állapotmentes Streamable HTTP, csak nyilvános adat.
    # A DNS-rebinding elleni védelem helyi szervereknek szól; ez nyilvános, hitelesítés nélküli olvasás.
    mcp_app = mcp.streamable_http_app(
        stateless_http=True,
        json_response=True,
        transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
    )

    kezelo = mcp.session_manager  # ehhez az alkalmazáspéldányhoz tartozó munkamenet-kezelő

    @asynccontextmanager
    async def eletciklus(_):
        async with kezelo.run():
            yield

    app = FastAPI(title="Rendezvénynaptár API", version="0.4.0", lifespan=eletciklus)
    app.router.routes.extend(
        mcp_app.routes
    )  # POST /mcp – nem része az OpenAPI-szerződésnek, az MCP a saját protokollja
    hibak.bekot(app)

    # Élő-e a folyamat (liveness): adatbázis nélkül, hogy egy adatbázis-hiba ne indítsa újra a példányt
    @app.get("/api/health", include_in_schema=False)
    def health():
        return {"allapot": "rendben", "env": b.env}

    # Kiszolgálhat-e (readiness): elérhető az adatbázis, és a séma a kód migrációs fején áll (SPEC 004)
    app.include_router(allapot.router)
    app.include_router(metrika.router(b.metrika_token))

    app.include_router(kozzetetel)
    app.include_router(push)
    app.include_router(jogosultsag)
    app.include_router(szerepkorok)
    app.include_router(rendezvenyek)
    app.include_router(munkafolyamat)
    app.include_router(dokumentumok)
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
    if b.cors_eredetek:  # K-08: bárhonnan beágyazható; csak olvasás (GET), süti nélkül
        app.add_middleware(
            CORSMiddleware,
            allow_origins=list(b.cors_eredetek),
            allow_methods=["GET"],
            allow_credentials=False,
        )
    app.add_middleware(NyilvanosKorlat, perc=b.nyilvanos_korlat_perc)
    # Legkívül: kérésazonosító, hozzáférési napló és kérésmetrikák – a korlát elutasítása (429) is látsszon
    app.add_middleware(naplo.KeresNaplo)
    return app


app = letrehoz()
