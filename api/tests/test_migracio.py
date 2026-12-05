"""2. lépés: migrációk (REQ-050, REQ-051) – mindegyik visszafordítható."""

from alembic import command
from sqlalchemy import inspect

from app import db
from tests.conftest import alembic_config


def test_tablak_letrejonnek():
    nevek = set(inspect(db.motor()).get_table_names())
    assert {"egyseg", "felhasznalo", "szerepkor"} <= nevek


def test_downgrade_es_upgrade_ujra_lefut():
    command.downgrade(alembic_config(), "base")
    assert "szerepkor" not in inspect(db.motor()).get_table_names()
    command.upgrade(alembic_config(), "head")
    assert "szerepkor" in inspect(db.motor()).get_table_names()


def test_a_modellek_es_a_migraciok_egyeznek():
    """Ha a modell változik, de migráció nem készül, ez a teszt elbukik (alembic check)."""
    command.check(alembic_config())
