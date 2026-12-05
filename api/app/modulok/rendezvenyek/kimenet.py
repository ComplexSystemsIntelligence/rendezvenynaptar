"""A Rendezveny válaszséma összeállítása a modellből."""

from sqlalchemy.orm import Session

from app.modulok.rendezvenyek import service
from app.modulok.rendezvenyek.models import Rendezveny
from app.modulok.rendezvenyek.schemas import Rendezveny as RendezvenyKi


def rendezveny_ki(s: Session, r: Rendezveny) -> RendezvenyKi:
    return RendezvenyKi(
        id=r.id,
        cim=r.cim,
        leiras=r.leiras,
        kezdes=r.kezdes,
        befejezes=r.befejezes,
        helyszin=r.helyszin,
        egyseg_id=r.egyseg_id,
        tipus_id=r.tipus_id,
        lathatosag=r.lathatosag,
        kiemelt=r.kiemelt,
        megjegyzes=r.megjegyzes,
        felelosok=[{"nev": fe.nev, "email": fe.email} for fe in r.felelosok],
        allapot=r.allapot,
        letrehozva=r.letrehozva,
        jovahagyta=r.jovahagyo.nev if r.jovahagyo else None,
        jovahagyva=r.jovahagyva,
        visszakuldes_indoklasa=r.visszakuldes_indoklasa,
        igenyek=r.igenyek,
        mediaigenyek=r.mediaigenyek,
        figyelmeztetesek=service.figyelmeztetesek(s, r),
    )
