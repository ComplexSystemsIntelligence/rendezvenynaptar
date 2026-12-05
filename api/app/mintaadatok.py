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
    Campus,
    Egyseg,
    Felelos,
    Felhasznalo,
    Lathatosag,
    Mediaigeny,
    Rendezveny,
    Szerep,
    Szerepkor,
    Tema,
)
from app.sema import BUDAPEST


def betolt(s: Session) -> None:
    if s.scalar(select(func.count()).select_from(Egyseg)):
        print("Az adatbázis nem üres – a mintaadatok nem töltődnek be.")
        return
    inf = Egyseg(nev="Informatikai Intézet", kar="Műszaki Informatikai Kar")
    gtk = Egyseg(nev="Gazdaságtudományi Kar Dékáni Hivatal", kar="Gazdaságtudományi Kar")
    komm = Egyseg(nev="Kommunikációs Iroda", kar=None)
    s.add_all([inf, gtk, komm])
    s.flush()
    # A témák és a campusok a 0006-os migrációval kerülnek az adatbázisba (SPEC 003, a honlap kategóriái)
    tema = {t.nev: t for t in s.scalars(select(Tema))}
    campus = {c.nev: c for c in s.scalars(select(Campus))}

    def felhasznalo(nev, email, *szerepek):
        f = Felhasznalo(nev=nev, email=email)
        f.szerepkorok = [Szerepkor(egyseg_id=e.id, szerep=sz) for sz, e in szerepek]
        s.add(f)
        return f

    szervezo = felhasznalo("Szervező Szilvia", "szervezo@pelda.hu", (Szerep.szervezo, inf))
    munkatars = felhasznalo("Munkatárs Márton", "munkatars@pelda.hu")  # szerepkör nélkül (ADR-0006)
    felhasznalo("Kommunikációs Kata", "komm@pelda.hu", (Szerep.kommunikacio, komm))
    felhasznalo("Egységgazda Ede", "gazda@pelda.hu", (Szerep.egysegazda, inf), (Szerep.egysegazda, gtk))
    felhasznalo("GTK Gábor", "gtk@pelda.hu", (Szerep.szervezo, gtk))
    s.flush()

    ma = datetime.now(BUDAPEST).replace(hour=10, minute=0, second=0, microsecond=0)
    for i, (cim, egyseg, allapot, lathatosag, temak, campusok) in enumerate(
        [
            (
                "Nyílt labornap",
                inf,
                Allapot.kozzetett,
                Lathatosag.nyilvanos,
                ["Tudomány", "Egyetemi élet"],
                ["Veszprém"],
            ),
            ("Doktori műhely", inf, Allapot.piszkozat, Lathatosag.egyetemi, ["Tudomány"], ["Veszprém"]),
            (
                "Intézeti értekezlet",
                inf,
                Allapot.piszkozat,
                Lathatosag.egysegen_beluli,
                ["Egyetemi élet"],
                ["Veszprém"],
            ),
            (
                "Pénzügyi kerekasztal",
                gtk,
                Allapot.kozzetett,
                Lathatosag.nyilvanos,
                ["Tudomány"],
                ["Nagykanizsa"],
            ),
            (
                "Campusfutás",
                gtk,
                Allapot.kozzetett,
                Lathatosag.nyilvanos,
                ["Sport", "Fenntarthatóság"],
                ["Zalaegerszeg", "Nagykanizsa"],
            ),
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
            letrehozo_id=(szervezo if i % 2 == 0 else munkatars).id,
        )
        r.temak = [tema[n] for n in temak]
        r.campusok = [campus[n] for n in campusok]
        if allapot == Allapot.kozzetett:
            r.kozzetevo_id, r.kozzeteve = szervezo.id, ma
        r.felelosok = [Felelos(nev="Szervező Szilvia", email="szervezo@pelda.hu")]
        s.add(r)
        s.flush()
        if i == 0:
            s.add(Mediaigeny(rendezveny_id=r.id, tipus="foto", hatarido=date.today() + timedelta(days=5)))
    s.commit()
    print("Mintaadatok betöltve: 3 egység, 5 felhasználó, 5 rendezvény.")


if __name__ == "__main__":
    if beallitasok().env == "eles":
        raise SystemExit("Élesben a mintaadatok nem tölthetők be.")
    with Session(db.motor()) as s:
        betolt(s)
