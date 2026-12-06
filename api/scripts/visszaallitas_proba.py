"""Mentés–visszaállítás próba (16. modul, SPEC 004, REQ-305).

Egy mentés csak akkor ér valamit, ha vissza is lehet állítani belőle. A szkript

1. logikai mentést készít a forrásadatbázisról (`pg_dump -Fc`), és megszámolja a táblák sorait;
2. a mentést egy új, ideiglenes adatbázisba állítja vissza (`pg_restore`);
3. összeveti a sorok számát és a séma migrációs változatát;
4. törli az ideiglenes adatbázist, és kiírja, mennyi ideig tartott (ez a visszaállítási idő becslése).

Használat (az api/ mappából):

    uv run python scripts/visszaallitas_proba.py                 # a DATABASE_URL adatbázisán
    PG_ESZKOZ="docker exec -i <konténer>" uv run python scripts/visszaallitas_proba.py

A `PG_ESZKOZ` előtag akkor kell, ha a pg_dump helyi változata régebbi a kiszolgálóénál (a pg_dump nem ment
újabb kiszolgálóról); ilyenkor a kiszolgáló konténerében lévő eszközt használjuk. Éles adatbázison a
próbát ember futtatja, éles hozzáféréssel; az ágensnek ilyen hozzáférése nincs (alapelvek, 7. pont).
"""

import os
import shlex
import subprocess  # noqa: S404 – rögzített parancsok, shell nélkül
import sys
import tempfile
import time
from datetime import UTC, datetime

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url


def sorszamok(url: str) -> tuple[dict[str, int], str]:
    motor = create_engine(url)
    try:
        with motor.connect() as k:
            tablak = k.execute(
                text("SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename")
            ).scalars()
            szamok = {t: k.execute(text(f'SELECT count(*) FROM "{t}"')).scalar_one() for t in tablak}  # noqa: S608
            sema = k.execute(text("SELECT version_num FROM alembic_version")).scalar_one()
    finally:
        motor.dispose()
    return szamok, sema


def pg(parancs: list[str], url, **kw) -> subprocess.CompletedProcess:
    elotag = shlex.split(os.environ.get("PG_ESZKOZ", ""))
    kapcsolat = ["-h", url.host or "localhost", "-p", str(url.port or 5432), "-U", url.username]
    if elotag:  # konténerben: a kiszolgáló helyi, alapértelmezett címén
        kapcsolat = ["-U", url.username]
    kornyezet = {**os.environ, "PGPASSWORD": url.password or ""}
    return subprocess.run([*elotag, *parancs, *kapcsolat], env=kornyezet, check=True, **kw)  # noqa: S603


def proba(forras: str) -> dict:
    url = make_url(forras.replace("+psycopg", ""))
    ideiglenes = f"{url.database}_proba_{datetime.now(UTC):%Y%m%d%H%M%S}"
    kezdes = time.perf_counter()
    elotte, sema = sorszamok(forras)
    with tempfile.TemporaryFile() as mentes:
        pg(["pg_dump", "-Fc", "--no-owner", "-d", url.database], url, stdout=mentes)
        meret = mentes.tell()
        mentes.seek(0)
        pg(["createdb", ideiglenes], url)
        try:
            pg(["pg_restore", "--no-owner", "--exit-on-error", "-d", ideiglenes], url, stdin=mentes)
            utana, sema_utana = sorszamok(make_url(forras).set(database=ideiglenes).render_as_string(False))
        finally:
            pg(["dropdb", ideiglenes], url)
    elteres = {
        t: (elotte.get(t), utana.get(t))
        for t in elotte.keys() | utana.keys()
        if elotte.get(t) != utana.get(t)
    }
    return {
        "rendben": not elteres and sema == sema_utana,
        "sema": sema,
        "tablak": len(elotte),
        "sorok": sum(elotte.values()),
        "elteres": elteres,
        "mentes_bajt": meret,
        "ido_mp": round(time.perf_counter() - kezdes, 1),
    }


if __name__ == "__main__":
    eredmeny = proba(os.environ["DATABASE_URL"])
    for kulcs, ertek in eredmeny.items():
        print(f"{kulcs}: {ertek}")
    sys.exit(0 if eredmeny["rendben"] else 1)
