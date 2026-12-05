"""Mentés–visszaállítás próba (15. modul, SPEC 004)."""

import os
import re
import subprocess

import pytest
from sqlalchemy import text

from app import db
from app.config import beallitasok


def _pg_dump_hasznalhato() -> bool:
    """A pg_dump nem ment nála újabb kiszolgálóról; ilyenkor a PG_ESZKOZ előtag kell (lásd a szkriptet)."""
    if os.environ.get("PG_ESZKOZ"):
        return True
    try:
        kimenet = subprocess.run(["pg_dump", "--version"], capture_output=True, text=True, check=True).stdout  # noqa: S607
    except (OSError, subprocess.CalledProcessError):
        return False
    with db.motor().connect() as k:
        kiszolgalo = k.execute(text("SHOW server_version_num")).scalar_one()
    return int(re.search(r"\) (\d+)", kimenet).group(1)) >= int(kiszolgalo) // 10000


def test_req305_visszaallitas_megegyezik_a_forrassal(sz):
    """REQ-305, AC-305a: a mentésből ideiglenes adatbázisba visszaállított adat sorai és sémája egyezik."""
    if not _pg_dump_hasznalhato():
        pytest.skip(
            "a helyi pg_dump régebbi a kiszolgálónál; a CI a szolgáltatáskonténer eszközével futtatja"
        )
    from scripts.visszaallitas_proba import proba

    eredmeny = proba(beallitasok().database_url)
    assert eredmeny["rendben"], eredmeny["elteres"]
    assert eredmeny["sorok"] > 0 and eredmeny["tablak"] >= 10 and eredmeny["mentes_bajt"] > 0
