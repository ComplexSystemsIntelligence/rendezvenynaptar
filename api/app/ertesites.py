"""Értesítések: a kérés tranzakciójában kimenő sorba (outbox) írjuk, a háttérfolyamat küldi el.

Miért outbox? Ha a kérés közben közvetlenül e-mailt küldenénk, egy későbbi hiba miatt visszagörgetett
tranzakció után is elmenne a levél – vagy fordítva: a levélküldő lassúsága a felhasználót várakoztatná.
Így az értesítés pontosan akkor létezik, amikor az állapotváltás is (11. modul, ADR-0005).
A naplóba címzett nem kerül (NFR-03)."""

import logging
from dataclasses import dataclass, field
from typing import Protocol

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db import munkamenet

log = logging.getLogger("rendezvenynaptar.ertesites")


class Ertesito(Protocol):
    def kuld(self, cimzettek: list[str], targy: str, szoveg: str) -> None: ...


class KimenoSorErtesito:
    """Éles és fejlesztői alapértelmezés: a kérés munkamenetébe ír, a véglegesítéssel együtt jön létre."""

    def __init__(self, s: Session):
        self.s = s

    def kuld(self, cimzettek: list[str], targy: str, szoveg: str) -> None:
        from app.modulok.ertesites.models import KimenoErtesites

        if not cimzettek:
            return
        self.s.add(KimenoErtesites(cimzettek=sorted(set(cimzettek)), targy=targy, szoveg=szoveg))
        log.info("értesítés sorba állítva: %s (%d címzett)", targy, len(cimzettek))


@dataclass
class MemoriaErtesito:
    """Tesztekhez: az elküldött értesítéseket megjegyzi."""

    kuldott: list[tuple[list[str], str, str]] = field(default_factory=list)

    def kuld(self, cimzettek: list[str], targy: str, szoveg: str) -> None:
        self.kuldott.append((sorted(cimzettek), targy, szoveg))


def ertesito(s: Session = Depends(munkamenet)) -> Ertesito:  # noqa: B008
    """FastAPI-függőség; a tesztek az app.dependency_overrides-szal cserélhetik."""
    return KimenoSorErtesito(s)
