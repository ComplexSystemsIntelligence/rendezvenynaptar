"""Háttérdokumentumok feltöltése, letöltése, törlése (REQ-207).

Biztonsági szabályok: engedélyezett típuslista a fájl *tartalma* (aláírása) alapján, nem csak a kiterjesztés
szerint; méretkorlát; a letöltés mindig `attachment`, így a böngésző nem futtatja a tartalmat; csak
bejelentkezett munkatárs, aki a rendezvényt látja. Feltöltés és törlés naplózva (REQ-202)."""

from sqlalchemy.orm import Session

from app.hibak import Problema
from app.modulok.dokumentumok.models import Dokumentum
from app.modulok.dokumentumok.tar import Tar
from app.modulok.jogosultsag.models import Felhasznalo
from app.modulok.munkafolyamat.models import NaploBejegyzes
from app.modulok.rendezvenyek import service as rendezvenyek
from app.modulok.rendezvenyek.models import Allapot

LEGNAGYOBB = 20 * 1024 * 1024  # 20 MB (SPEC 003)

# kiterjesztés → (MIME-típus, a fájl elejének ellenőrzése)
_ZIP = b"PK\x03\x04"  # a docx, xlsx, pptx zip-konténer
ENGEDELYEZETT = {
    ".pdf": ("application/pdf", lambda b: b.startswith(b"%PDF-")),
    ".docx": (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        lambda b: b.startswith(_ZIP),
    ),
    ".xlsx": (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        lambda b: b.startswith(_ZIP),
    ),
    ".pptx": (
        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        lambda b: b.startswith(_ZIP),
    ),
    ".png": ("image/png", lambda b: b.startswith(b"\x89PNG\r\n\x1a\n")),
    ".jpg": ("image/jpeg", lambda b: b.startswith(b"\xff\xd8\xff")),
    ".jpeg": ("image/jpeg", lambda b: b.startswith(b"\xff\xd8\xff")),
}


def _hiba(uzenet: str) -> Problema:
    return Problema(422, "A fájl nem tölthető fel.", [{"mezo": "fajl", "uzenet": uzenet}])


def feltolt(
    s: Session, t: Tar, f: Felhasznalo, rendezveny_id: int, fajlnev: str, tartalom: bytes
) -> Dokumentum:
    r = rendezvenyek.lekerdez(s, f, rendezveny_id)
    if r.allapot == Allapot.lemondott:
        raise Problema(409, "Lemondott rendezvényhez nem tölthető fel dokumentum.")
    if len(tartalom) > LEGNAGYOBB:
        raise _hiba("legfeljebb 20 MB lehet")
    if not tartalom:
        raise _hiba("üres fájl")
    kiterjesztes = "." + fajlnev.rsplit(".", 1)[-1].lower() if "." in fajlnev else ""
    if kiterjesztes not in ENGEDELYEZETT:
        raise _hiba("csak PDF, Word, Excel, PowerPoint, PNG vagy JPEG tölthető fel")
    mime, ellenor = ENGEDELYEZETT[kiterjesztes]
    if not ellenor(tartalom[:16]):
        raise _hiba("a fájl tartalma nem felel meg a kiterjesztésének")
    nev = fajlnev.replace("/", "_").replace("\\", "_")[-255:]
    d = Dokumentum(
        rendezveny_id=r.id,
        fajlnev=nev,
        tipus=mime,
        meret=len(tartalom),
        tarolo_kulcs=t.ment(tartalom),
        feltolto_id=f.id,
    )
    s.add(d)
    s.add(
        NaploBejegyzes(
            rendezveny_id=r.id,
            felhasznalo_id=f.id,
            regi_allapot=r.allapot,
            uj_allapot=r.allapot,
            mezok=["dokumentumok"],
            megjegyzes=f"feltöltve: {nev}",
        )
    )
    s.flush()
    return d


def _dokumentum(s: Session, f: Felhasznalo, dokumentum_id: int) -> Dokumentum:
    d = s.get(Dokumentum, dokumentum_id)
    if d is None:
        raise Problema(404, "Nincs ilyen dokumentum.")
    rendezvenyek.lekerdez(s, f, d.rendezveny_id)  # 404, ha a rendezvény nem látható
    return d


def letolt(s: Session, t: Tar, f: Felhasznalo, dokumentum_id: int) -> tuple[Dokumentum, bytes]:
    d = _dokumentum(s, f, dokumentum_id)
    return d, t.olvas(d.tarolo_kulcs)


def torol(s: Session, t: Tar, f: Felhasznalo, dokumentum_id: int) -> None:
    d = _dokumentum(s, f, dokumentum_id)
    r = rendezvenyek.lekerdez(s, f, d.rendezveny_id)
    s.add(
        NaploBejegyzes(
            rendezveny_id=r.id,
            felhasznalo_id=f.id,
            regi_allapot=r.allapot,
            uj_allapot=r.allapot,
            mezok=["dokumentumok"],
            megjegyzes=f"törölve: {d.fajlnev}",
        )
    )
    kulcs = d.tarolo_kulcs
    s.delete(d)
    s.flush()
    t.torol(kulcs)
