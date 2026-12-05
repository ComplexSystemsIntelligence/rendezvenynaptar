"""Alembic-környezet: az adatbázis címe a DATABASE_URL-ből, a modellek az app.modellek-ből."""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine

from app.config import beallitasok
from app.modellek import Alap

if context.config.config_file_name:
    fileConfig(
        context.config.config_file_name, disable_existing_loggers=False
    )  # különben a tesztek naplója néma


def futtat() -> None:
    motor = create_engine(beallitasok().database_url)
    with motor.connect() as kapcsolat:
        context.configure(connection=kapcsolat, target_metadata=Alap.metadata, compare_type=True)
        with context.begin_transaction():
            context.run_migrations()


futtat()
