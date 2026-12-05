"""Nyilvános naptár (REQ-040, REQ-041, REQ-043, REQ-027, NFR-03)."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session, raiseload

from app.modulok.jogosultsag.models import Egyseg
from app.modulok.kozzetetel.schemas import NyilvanosRendezveny
from app.modulok.rendezvenyek.models import Allapot, Lathatosag, Rendezveny, RendezvenyTipus

# Technikai alapértékek (PLAN 001), nem üzleti szabályok
ALAP_IDOABLAK = timedelta(days=92)
LEGFELJEBB = 500


def nyilvanos(
    s: Session, tol: datetime | None, ig: datetime | None, egyseg: int | None, tipus: int | None = None
) -> list[NyilvanosRendezveny]:
    tol = tol or datetime.now(UTC)
    ig = ig or tol + ALAP_IDOABLAK
    q = (
        select(Rendezveny)
        # A kapcsolódó adat (felelősök, igények, felhasználók) be sem töltődik; ha egy későbbi
        # módosítás mégis hozzányúlna, kivétel jelzi (NFR-03 szerkezeti védelme).
        .options(raiseload("*"))
        .where(
            Rendezveny.lathatosag == Lathatosag.nyilvanos,
            Rendezveny.jovahagyva.is_not(None),  # csak ami valaha jóvá lett hagyva
            Rendezveny.allapot.in_((Allapot.jovahagyott, Allapot.lemondott)),
            Rendezveny.kezdes >= tol,
            Rendezveny.kezdes <= ig,
        )
    )
    if egyseg:
        q = q.where(Rendezveny.egyseg_id == egyseg)
    if tipus:
        q = q.where(Rendezveny.tipus_id == tipus)
    sorok = s.scalars(q.order_by(Rendezveny.kezdes).limit(LEGFELJEBB)).all()
    egysegek = {e.id: e for e in s.scalars(select(Egyseg).where(Egyseg.id.in_({r.egyseg_id for r in sorok})))}
    tipusok = {t.id: t for t in s.scalars(select(RendezvenyTipus))}
    return [
        NyilvanosRendezveny(
            id=r.id,
            cim=r.cim,
            leiras=r.leiras,
            kezdes=r.kezdes,
            befejezes=r.befejezes,
            helyszin=r.helyszin,
            egyseg=egysegek[r.egyseg_id],
            tipus=tipusok.get(r.tipus_id),
            elmarad=r.allapot == Allapot.lemondott,
        )
        for r in sorok
    ]


def tipusok(s: Session) -> list[RendezvenyTipus]:
    """A rendezvénytípusok listája (REQ-006) – a szűrőkhöz és az űrlaphoz."""
    return list(s.scalars(select(RendezvenyTipus).order_by(RendezvenyTipus.nev)))
