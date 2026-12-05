"""A rendezvény állapotgépe közös karbantartás mellett (ADR-0006, REQ-203, REQ-027).

    piszkozat ──kozzetetel──▶ kozzetett
        ▲                        │
        └──────visszavonas───────┘
    piszkozat, kozzetett ──lemondas──▶ lemondott

A korábbi, jóváhagyásos változat (öt állapot, REQ-020…025) az m10-dontesek címkén olvasható.
"""

import enum

from app.modulok.rendezvenyek.models import Allapot as A


class Muvelet(enum.StrEnum):
    kozzetetel = "kozzetetel"
    visszavonas = "visszavonas"
    lemondas = "lemondas"


ATMENETEK: dict[tuple[A, Muvelet], A] = {
    (A.piszkozat, Muvelet.kozzetetel): A.kozzetett,  # REQ-203
    (A.kozzetett, Muvelet.visszavonas): A.piszkozat,  # REQ-203
    (A.piszkozat, Muvelet.lemondas): A.lemondott,  # REQ-027
    (A.kozzetett, Muvelet.lemondas): A.lemondott,  # REQ-027
}


class TiltottAtmenet(Exception):
    def __init__(self, allapot: A, muvelet: Muvelet):
        super().__init__(f"„{muvelet.value}” nem megengedett „{allapot.value}” állapotban")
        self.allapot, self.muvelet = allapot, muvelet


def kovetkezo(allapot: A, muvelet: Muvelet) -> A:
    try:
        return ATMENETEK[(allapot, muvelet)]
    except KeyError:
        raise TiltottAtmenet(allapot, muvelet) from None
