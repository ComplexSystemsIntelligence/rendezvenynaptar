"""Nyilvános naptár (REQ-040, REQ-041, REQ-043, REQ-027, REQ-206, NFR-03)."""

from collections import defaultdict
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session, raiseload

from app.modulok.jogosultsag.models import Egyseg
from app.modulok.jogosultsag.schemas import EgysegKi
from app.modulok.kozzetetel.schemas import NyilvanosRendezveny
from app.modulok.rendezvenyek.models import (
    Allapot,
    Campus,
    Lathatosag,
    Rendezveny,
    Tema,
    rendezveny_campus,
    rendezveny_tema,
)

# Technikai alapértékek (PLAN 001), nem üzleti szabályok
ALAP_IDOABLAK = timedelta(days=92)
LEGFELJEBB = 500


def nyilvanos(
    s: Session,
    tol: datetime | None,
    ig: datetime | None,
    egyseg: int | None,
    temak: list[int] | None = None,
    campusok: list[int] | None = None,
) -> list[NyilvanosRendezveny]:
    """REQ-206: több téma vagy campus esetén bármelyik egyezése elég."""
    tol = tol or datetime.now(UTC)
    ig = ig or tol + ALAP_IDOABLAK
    q = (
        select(Rendezveny)
        # A kapcsolódó adat (felelősök, igények, dokumentumok, felhasználók) be sem töltődik; ha egy későbbi
        # módosítás mégis hozzányúlna, kivétel jelzi (NFR-03 szerkezeti védelme).
        .options(raiseload("*"))
        .where(
            Rendezveny.lathatosag == Lathatosag.nyilvanos,
            Rendezveny.kozzeteve.is_not(None),  # csak ami valaha közzé volt téve (REQ-203)
            Rendezveny.allapot.in_((Allapot.kozzetett, Allapot.lemondott)),
            Rendezveny.kezdes >= tol,
            Rendezveny.kezdes <= ig,
        )
    )
    if egyseg:
        q = q.where(Rendezveny.egyseg_id == egyseg)
    if temak:
        q = q.where(
            Rendezveny.id.in_(
                select(rendezveny_tema.c.rendezveny_id).where(rendezveny_tema.c.tema_id.in_(temak))
            )
        )
    if campusok:
        q = q.where(
            Rendezveny.id.in_(
                select(rendezveny_campus.c.rendezveny_id).where(rendezveny_campus.c.campus_id.in_(campusok))
            )
        )
    sorok = s.scalars(q.order_by(Rendezveny.kezdes).limit(LEGFELJEBB)).all()
    idk = [r.id for r in sorok]
    egysegek = {e.id: e for e in s.scalars(select(Egyseg).where(Egyseg.id.in_({r.egyseg_id for r in sorok})))}
    r_temak, r_campusok = defaultdict(list), defaultdict(list)
    for rid, t in s.execute(
        select(rendezveny_tema.c.rendezveny_id, Tema)
        .join(Tema)
        .where(rendezveny_tema.c.rendezveny_id.in_(idk))
        .order_by(Tema.nev)
    ):
        r_temak[rid].append(t)
    for rid, c in s.execute(
        select(rendezveny_campus.c.rendezveny_id, Campus)
        .join(Campus)
        .where(rendezveny_campus.c.rendezveny_id.in_(idk))
        .order_by(Campus.nev)
    ):
        r_campusok[rid].append(c)
    return [
        NyilvanosRendezveny(
            id=r.id,
            cim=r.cim,
            leiras=r.leiras,
            kezdes=r.kezdes,
            befejezes=r.befejezes,
            helyszin=r.helyszin,
            egyseg=EgysegKi.model_validate(egysegek[r.egyseg_id]),
            temak=r_temak[r.id],
            campusok=r_campusok[r.id],
            elmarad=r.allapot == Allapot.lemondott,
        )
        for r in sorok
    ]
