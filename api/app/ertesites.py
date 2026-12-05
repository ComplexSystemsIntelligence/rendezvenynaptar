"""Értesítések cserélhető interfész mögött (PLAN 001). Most szinkron; a háttérfeladatos,
e-mailt küldő változat a 10. modulban készül. A naplóba címzett nem kerül (NFR-03)."""

import logging
from dataclasses import dataclass, field
from typing import Protocol

log = logging.getLogger("rendezvenynaptar.ertesites")


class Ertesito(Protocol):
    def kuld(self, cimzettek: list[str], targy: str, szoveg: str) -> None: ...


class NaploErtesito:
    """Fejlesztői alapértelmezés: csak a tárgyat és a címzettek számát naplózza."""

    def kuld(self, cimzettek: list[str], targy: str, szoveg: str) -> None:
        log.info("értesítés: %s (%d címzett)", targy, len(cimzettek))


@dataclass
class MemoriaErtesito:
    """Tesztekhez: az elküldött értesítéseket megjegyzi."""

    kuldott: list[tuple[list[str], str, str]] = field(default_factory=list)

    def kuld(self, cimzettek: list[str], targy: str, szoveg: str) -> None:
        self.kuldott.append((sorted(cimzettek), targy, szoveg))


_alapertelmezett = NaploErtesito()


def ertesito() -> Ertesito:
    """FastAPI-függőség; a tesztek az app.dependency_overrides-szal cserélik."""
    return _alapertelmezett
