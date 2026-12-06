"""A Rendezveny válaszséma összeállítása a modellből."""

from sqlalchemy.orm import Session

from app.modulok.rendezvenyek import service
from app.modulok.rendezvenyek.models import Rendezveny
from app.modulok.rendezvenyek.schemas import Cimke, Dokumentum, FelelosSema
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
        temak=[Cimke(id=t.id, nev=t.nev) for t in r.temak],
        campusok=[Cimke(id=c.id, nev=c.nev) for c in r.campusok],
        lathatosag=r.lathatosag,
        kiemelt=r.kiemelt,
        megjegyzes=r.megjegyzes,
        felelosok=[FelelosSema(nev=fe.nev, email=fe.email) for fe in r.felelosok],
        allapot=r.allapot,
        letrehozva=r.letrehozva,
        kozzetette=r.kozzetevo.nev if r.kozzetevo else None,
        kozzeteve=r.kozzeteve,
        modositotta=r.modosito.nev if r.modosito else None,
        modositva=r.modositva,
        igenyek=r.igenyek,
        mediaigenyek=r.mediaigenyek,
        dokumentumok=[
            Dokumentum(
                id=d.id,
                fajlnev=d.fajlnev,
                meret=d.meret,
                tipus=d.tipus,
                feltoltve=d.feltoltve,
                feltoltotte=d.feltolto.nev,
            )
            for d in r.dokumentumok
        ],
        figyelmeztetesek=service.figyelmeztetesek(s, r),
    )
