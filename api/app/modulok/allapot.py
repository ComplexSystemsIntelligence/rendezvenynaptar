"""Készenléti ellenőrzés (readiness, SPEC 004, REQ-301).

A `/api/health` csak azt mondja meg, hogy a folyamat él; a platform ennek bukására indítja újra a
példányt. A `/api/ready` azt, hogy a példány kiszolgálhat-e: elérhető az adatbázis, és a séma azon a
migráción áll, amelyre a kód épül. Ha a telepítés a migráció előtt indítaná el az új kódot, vagy a
migráció elbukott, a példány 503-at ad, és a platform nem irányít rá forgalmat.
"""

from functools import lru_cache
from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app import db

API = Path(__file__).resolve().parents[2]
router = APIRouter()


@lru_cache
def kod_feje() -> str:
    """A kódban lévő legfrissebb migráció azonosítója."""
    c = Config()
    c.set_main_option("script_location", str(API / "alembic"))
    return ScriptDirectory.from_config(c).get_current_head() or ""


def ellenoriz() -> tuple[bool, dict]:
    try:
        with db.motor().connect() as k:
            k.execute(text("SELECT 1"))
            sema = k.execute(text("SELECT version_num FROM alembic_version")).scalar()
    except SQLAlchemyError as e:
        # Az ok típusa elég; a kapcsolati szöveg jelszót vagy gépnevet tartalmazhat
        return False, {"adatbazis": "elerhetetlen", "hiba": type(e).__name__}
    if sema != kod_feje():
        return False, {"adatbazis": "rendben", "sema": sema, "vart_sema": kod_feje()}
    return True, {"adatbazis": "rendben", "sema": sema}


@router.get("/api/ready", include_in_schema=False)
def ready() -> JSONResponse:
    kesz, reszletek = ellenoriz()
    return JSONResponse(
        {"allapot": "kesz" if kesz else "nem_kesz", **reszletek}, status_code=200 if kesz else 503
    )
