"""Fejlesztői mintaadatok: `uv run python -m app.mintaadatok` (csak üres adatbázisra, élesben nem fut).

Tesztfelhasználók a fejlesztői bejelentkezéshez:
  http://localhost:8000/api/fejlesztoi/bejelentkezes?email=szervezo@pelda.hu
"""

from datetime import date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import db
from app.config import beallitasok
from app.modellek import (
    Allapot,
    Egyseg,
    Felelos,
    Felhasznalo,
    Lathatosag,
    Mediaigeny,
    Rendezveny,
    RendezvenyTipus,
    Szerep,
    Szerepkor,
)
from app.sema import BUDAPEST


def betolt(s: Session) -> None:
    if s.scalar(select(func.count()).select_from(Egyseg)):
        print("Az adatbázis nem üres – a mintaadatok nem töltődnek be.")
        return
    inf = Egyseg(nev="Informatikai Intézet", kar="Műszaki Informatikai Kar")
    gtk = Egyseg(nev="Gazdaságtudományi Kar Dékáni Hivatal", kar="Gazdaságtudományi Kar")
    komm = Egyseg(nev="Kommunikációs Iroda", kar=None)
    # Fejlesztői mintaadat – a végleges típuslistát a K-10 dönti el (kommunikációs iroda)
    tipusok = [RendezvenyTipus(nev=n) for n in ("Előadás", "Konferencia", "Nyílt nap", "Kulturális program")]
    s.add_all([inf, gtk, komm, *tipusok])
    s.flush()

    def felhasznalo(nev, email, *szerepek):
        f = Felhasznalo(nev=nev, email=email)
        f.szerepkorok = [Szerepkor(egyseg_id=e.id, szerep=sz) for sz, e in szerepek]
        s.add(f)
        return f

    szervezo = felhasznalo("Szervező Szilvia", "szervezo@pelda.hu", (Szerep.szervezo, inf))
    jovahagyo = felhasznalo("Jóváhagyó János", "jovahagyo@pelda.hu", (Szerep.jovahagyo, inf))
    felhasznalo("Kommunikációs Kata", "komm@pelda.hu", (Szerep.kommunikacio, komm))
    felhasznalo("Egységgazda Ede", "gazda@pelda.hu", (Szerep.egysegazda, inf), (Szerep.egysegazda, gtk))
    felhasznalo("GTK Gábor", "gtk@pelda.hu", (Szerep.szervezo, gtk), (Szerep.jovahagyo, gtk))
    s.flush()

    ma = datetime.now(BUDAPEST).replace(hour=10, minute=0, second=0, microsecond=0)
    for i, (cim, egyseg, allapot, lathatosag) in enumerate(
        [
            ("Nyílt labornap", inf, Allapot.jovahagyott, Lathatosag.nyilvanos),
            ("Doktori műhely", inf, Allapot.bekuldott, Lathatosag.egyetemi),
            ("Intézeti értekezlet", inf, Allapot.piszkozat, Lathatosag.egysegen_beluli),
            ("Pénzügyi kerekasztal", gtk, Allapot.jovahagyott, Lathatosag.nyilvanos),
        ]
    ):
        r = Rendezveny(
            cim=cim,
            kezdes=ma + timedelta(days=7 * (i + 1)),
            befejezes=ma + timedelta(days=7 * (i + 1), hours=3),
            helyszin="Egyetem u. 10.",
            egyseg_id=egyseg.id,
            lathatosag=lathatosag,
            allapot=allapot,
            letrehozo_id=szervezo.id,
        )
        if allapot == Allapot.jovahagyott:
            r.jovahagyo_id, r.jovahagyva = jovahagyo.id, ma
        r.felelosok = [Felelos(nev="Szervező Szilvia", email="szervezo@pelda.hu")]
        s.add(r)
        s.flush()
        if i == 0:
            s.add(Mediaigeny(rendezveny_id=r.id, tipus="foto", hatarido=date.today() + timedelta(days=5)))
    s.commit()
    print("Mintaadatok betöltve: 3 egység, 5 felhasználó, 4 rendezvény.")


if __name__ == "__main__":
    if beallitasok().env == "eles":
        raise SystemExit("Élesben a mintaadatok nem tölthetők be.")
    with Session(db.motor()) as s:
        betolt(s)
