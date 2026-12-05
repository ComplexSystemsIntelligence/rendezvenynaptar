"""A rendezvény állapotgépe (REQ-020…024, REQ-027) – egyetlen táblázat, a kód ebből dönt.

piszkozat ──bekuldes──▶ bekuldott ──jovahagyas──▶ jovahagyott
    ▲                      │  │
    └─────visszavonas──────┘  └──visszakuldes──▶ visszakuldott ──bekuldes──▶ bekuldott
bármely (nem lemondott) ──lemondas──▶ lemondott
"""

import enum

from app.modulok.jogosultsag.models import Szerep
from app.modulok.rendezvenyek.models import Allapot as A


class Muvelet(enum.StrEnum):
    bekuldes = "bekuldes"
    visszavonas = "visszavonas"
    jovahagyas = "jovahagyas"
    visszakuldes = "visszakuldes"
    lemondas = "lemondas"


ATMENETEK: dict[tuple[A, Muvelet], A] = {
    (A.piszkozat, Muvelet.bekuldes): A.bekuldott,  # REQ-020
    (A.visszakuldott, Muvelet.bekuldes): A.bekuldott,
    (A.bekuldott, Muvelet.visszavonas): A.piszkozat,  # REQ-022
    (A.bekuldott, Muvelet.jovahagyas): A.jovahagyott,  # REQ-023
    (A.bekuldott, Muvelet.visszakuldes): A.visszakuldott,  # REQ-024
    **{(a, Muvelet.lemondas): A.lemondott for a in A if a != A.lemondott},  # REQ-027
}

# Ki hajthatja végre (a rendezvény szervező egységében) – REQ-025, NFR-04
JOGOSULTAK: dict[Muvelet, tuple[Szerep, ...]] = {
    Muvelet.bekuldes: (Szerep.szervezo,),
    Muvelet.visszavonas: (Szerep.szervezo,),
    Muvelet.jovahagyas: (Szerep.jovahagyo,),
    Muvelet.visszakuldes: (Szerep.jovahagyo,),
    Muvelet.lemondas: (Szerep.szervezo, Szerep.jovahagyo),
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
