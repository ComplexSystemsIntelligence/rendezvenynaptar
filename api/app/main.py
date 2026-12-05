"""Az alkalmazás összeállítása. Indítás: `uv run uvicorn app.main:app --reload`."""

from fastapi import FastAPI

from app import hibak
from app.azonositas import fejlesztoi_router
from app.config import beallitasok
from app.modulok.jogosultsag.routes import router as jogosultsag


def letrehoz() -> FastAPI:
    b = beallitasok()  # érvénytelen vagy veszélyes beállításnál itt leáll (ADR-0003)
    app = FastAPI(title="Rendezvénynaptár API", version="0.1.0")
    hibak.bekot(app)

    @app.get("/api/health", include_in_schema=False)
    def health():
        return {"allapot": "rendben", "env": b.env}

    app.include_router(jogosultsag)
    if b.auth_mode == "fejlesztoi":
        app.include_router(fejlesztoi_router)
    return app


app = letrehoz()
