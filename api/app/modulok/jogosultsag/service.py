"""Jogosultság-ellenőrzés a szolgáltatásrétegben (NFR-04, REQ-025)."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.hibak import Problema
from app.modulok.jogosultsag.models import Felhasznalo, Szerep, Szerepkor


def megkovetel(f: Felhasznalo, egyseg_id: int, *szerepek: Szerep) -> None:
    """403, ha a felhasználónak az egységben nincs a felsorolt szerepek egyike sem."""
    if not f.szerepei(egyseg_id) & set(szerepek):
        nevek = " vagy ".join(sz.value for sz in szerepek)
        raise Problema(403, f"Ehhez {nevek} szerepkör kell a rendezvény szervező egységében.")


def szerepkor_birtokosai(s: Session, szerep: Szerep) -> list[Felhasznalo]:
    """Bármely egységben adott szerepű felhasználók – pl. a kommunikációs munkatársak (REQ-027)."""
    return list(s.scalars(select(Felhasznalo).join(Szerepkor).where(Szerepkor.szerep == szerep).distinct()))
