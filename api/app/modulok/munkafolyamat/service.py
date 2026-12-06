"""Állapotváltások: látható-e → átmenet → mezők → napló → értesítés, egy tranzakcióban.
Közös karbantartás (ADR-0006): bármely munkatárs, aki a rendezvényt látja, végrehajthatja."""

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ertesites import Ertesito
from app.hibak import Problema
from app.modulok.jogosultsag.models import Felhasznalo, Szerep
from app.modulok.jogosultsag.service import szerepkor_birtokosai
from app.modulok.munkafolyamat.allapotgep import Muvelet, TiltottAtmenet, kovetkezo
from app.modulok.munkafolyamat.models import NaploBejegyzes
from app.modulok.rendezvenyek import service as rendezvenyek
from app.modulok.rendezvenyek.models import Rendezveny


def vegrehajt(
    s: Session, f: Felhasznalo, rendezveny_id: int, muvelet: Muvelet, ertesito: Ertesito
) -> Rendezveny:
    # Sorzár: két egyidejű művelet (például közzététel és lemondás) ne írja felül egymást
    s.execute(select(Rendezveny.id).where(Rendezveny.id == rendezveny_id).with_for_update())
    r = rendezvenyek.lekerdez(s, f, rendezveny_id)
    try:
        uj = kovetkezo(r.allapot, muvelet)
    except TiltottAtmenet as e:
        raise Problema(409, str(e)) from None
    regi, r.allapot = r.allapot, uj
    if muvelet == Muvelet.kozzetetel:
        r.kozzetevo = f
        r.kozzeteve = r.kozzeteve or datetime.now(UTC)  # az első közzététel ideje marad
    s.add(NaploBejegyzes(rendezveny_id=r.id, felhasznalo_id=f.id, regi_allapot=regi, uj_allapot=uj))
    s.flush()
    if muvelet == Muvelet.lemondas:  # REQ-406: a rendezvényt követő eszközök
        from app.modulok.push import service as push

        push.lemondaskor(s, r)
    if muvelet == Muvelet.lemondas and r.mediaigenyek:  # REQ-027: a médiaigények kezelői
        cimzettek = [k.email for k in szerepkor_birtokosai(s, Szerep.kommunikacio)]
        ertesito.kuld(cimzettek, f"Elmarad: {r.cim}", "A rendezvényt lemondták; a médiaigények tárgytalanok.")
    return r


def naplo(s: Session, f: Felhasznalo, rendezveny_id: int) -> list[NaploBejegyzes]:
    """NFR-05, REQ-202: a napló mindenkinek látható, aki a rendezvényt látja – a közös karbantartás
    átláthatóságát ez adja."""
    r = rendezvenyek.lekerdez(s, f, rendezveny_id)
    return list(
        s.scalars(
            select(NaploBejegyzes)
            .where(NaploBejegyzes.rendezveny_id == r.id)
            .order_by(NaploBejegyzes.idopont, NaploBejegyzes.id)
        )
    )
