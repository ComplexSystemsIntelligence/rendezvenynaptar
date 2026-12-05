"""Adatbázis-kapcsolat és munkamenet (SQLAlchemy 2)."""

from collections.abc import Iterator
from datetime import datetime
from typing import Annotated

from fastapi import Depends
from sqlalchemy import DateTime, MetaData, create_engine, func
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from app.config import beallitasok

# Egységes kényszernevek, hogy az Alembic-migrációk visszafordíthatók legyenek.
NEVKONVENCIO = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Alap(DeclarativeBase):
    metadata = MetaData(naming_convention=NEVKONVENCIO)


def letrehozva_oszlop() -> Mapped[datetime]:
    # timestamptz: az időpont mindig egyértelmű időzónával tárolódik (REQ-004)
    return mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


_motor = None
_gyar: sessionmaker[Session] | None = None


def motor():
    global _motor, _gyar
    if _motor is None:
        _motor = create_engine(beallitasok().database_url, pool_pre_ping=True)
        _gyar = sessionmaker(_motor, expire_on_commit=False)
    return _motor


def munkamenet() -> Iterator[Session]:
    """FastAPI-függőség: kérésenként egy munkamenet; hiba esetén visszagörgetés."""
    motor()
    assert _gyar is not None
    with _gyar() as s:
        try:
            yield s
            s.commit()
        except Exception:
            s.rollback()
            raise


# A végpontok így kérik a munkamenetet: `s: DB`
DB = Annotated[Session, Depends(munkamenet)]
