"""Állapotváltások végrehajtása: jogosultság → átmenet → mezők → napló → értesítés,
mindez egy tranzakcióban (a kérés munkamenete a végén véglegesít)."""

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ertesites import Ertesito
from app.hibak import Problema
from app.modulok.jogosultsag.models import Felhasznalo, Szerep
from app.modulok.jogosultsag.service import egyseg_szerepei, megkovetel, szerepkor_birtokosai
from app.modulok.jovahagyas.allapotgep import JOGOSULTAK, Muvelet, TiltottAtmenet, kovetkezo
from app.modulok.jovahagyas.models import NaploBejegyzes
from app.modulok.rendezvenyek import service as rendezvenyek
from app.modulok.rendezvenyek.models import Allapot, Rendezveny


def vegrehajt(
    s: Session,
    f: Felhasznalo,
    rendezveny_id: int,
    muvelet: Muvelet,
    ertesito: Ertesito,
    indoklas: str | None = None,
) -> Rendezveny:
    # Sorzár: két egyidejű döntés (pl. jóváhagyás és visszaküldés) ne írja felül egymást
    s.execute(select(Rendezveny.id).where(Rendezveny.id == rendezveny_id).with_for_update())
    r = rendezvenyek.lekerdez(s, f, rendezveny_id)
    megkovetel(f, r.egyseg_id, *JOGOSULTAK[muvelet])
    try:
        uj = kovetkezo(r.allapot, muvelet)
    except TiltottAtmenet as e:
        raise Problema(409, str(e)) from None

    regi = r.allapot
    r.allapot = uj
    if muvelet == Muvelet.jovahagyas:  # REQ-023
        r.jovahagyo, r.jovahagyva = f, datetime.now(UTC)
        r.visszakuldes_indoklasa = None
    elif muvelet == Muvelet.visszakuldes:  # REQ-024
        r.visszakuldes_indoklasa = indoklas
    s.add(
        NaploBejegyzes(
            rendezveny_id=r.id, felhasznalo_id=f.id, regi_allapot=regi, uj_allapot=uj, megjegyzes=indoklas
        )
    )
    s.flush()
    _ertesit(s, r, muvelet, regi, ertesito)
    return r


def _ertesit(s: Session, r: Rendezveny, muvelet: Muvelet, regi: Allapot, ertesito: Ertesito) -> None:
    if muvelet == Muvelet.bekuldes:  # REQ-021: az egység minden jóváhagyója
        cimzettek = [j.email for j in egyseg_szerepei(s, r.egyseg_id, Szerep.jovahagyo)]
        ertesito.kuld(cimzettek, f"Jóváhagyásra vár: {r.cim}", "Egy rendezvény jóváhagyásra vár.")
    elif muvelet == Muvelet.visszakuldes:  # REQ-024: a szervező
        ertesito.kuld([r.letrehozo.email], f"Visszaküldve: {r.cim}", r.visszakuldes_indoklasa or "")
    elif muvelet == Muvelet.lemondas and _van_mediaigeny(s, r):  # REQ-027: a médiaigények kezelői
        cimzettek = [k.email for k in szerepkor_birtokosai(s, Szerep.kommunikacio)]
        ertesito.kuld(cimzettek, f"Elmarad: {r.cim}", "A rendezvényt lemondták; a médiaigények tárgytalanok.")


def _van_mediaigeny(s: Session, r: Rendezveny) -> bool:
    """A médiaigények a 14. lépésben készülnek; addig nincs kit értesíteni."""
    return False


def naplo(s: Session, f: Felhasznalo, rendezveny_id: int) -> list[NaploBejegyzes]:
    """NFR-05: az érintett egység jóváhagyói tekinthetik meg."""
    r = rendezvenyek.lekerdez(s, f, rendezveny_id)
    megkovetel(f, r.egyseg_id, Szerep.jovahagyo)
    return list(
        s.scalars(
            select(NaploBejegyzes)
            .where(NaploBejegyzes.rendezveny_id == r.id)
            .order_by(NaploBejegyzes.idopont, NaploBejegyzes.id)
        )
    )
