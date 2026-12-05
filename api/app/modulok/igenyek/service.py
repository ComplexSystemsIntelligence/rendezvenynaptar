"""Igények: felvétel a rendezvényhez, és a kommunikációs feladatlista (REQ-010, REQ-011, REQ-030, REQ-031)."""

import enum

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.hibak import Problema
from app.modulok.igenyek.models import Mediaigeny, SzervezesiIgeny
from app.modulok.igenyek.models import MediaigenyAllapot as M
from app.modulok.igenyek.schemas import MediaigenyAdatok, SzervezesiIgenyAdatok
from app.modulok.jogosultsag.models import Felhasznalo, Szerep
from app.modulok.jogosultsag.service import megkovetel
from app.modulok.rendezvenyek import service as rendezvenyek
from app.modulok.rendezvenyek.models import Allapot, Rendezveny

# Igényt a szervező akkor vehet fel, amikor a rendezvény még szerkeszthető (REQ-022 szellemében)
FELVEHETO = (Allapot.piszkozat, Allapot.visszakuldott)


def _szerkesztheto(s: Session, f: Felhasznalo, rendezveny_id: int) -> Rendezveny:
    r = rendezvenyek.lekerdez(s, f, rendezveny_id)
    megkovetel(f, r.egyseg_id, Szerep.szervezo)
    if r.allapot not in FELVEHETO:
        raise Problema(409, f"„{r.allapot.value}” állapotú rendezvényhez nem vehető fel igény.")
    return r


def szervezesi_igeny(
    s: Session, f: Felhasznalo, rendezveny_id: int, a: SzervezesiIgenyAdatok
) -> SzervezesiIgeny:
    r = _szerkesztheto(s, f, rendezveny_id)
    i = SzervezesiIgeny(rendezveny_id=r.id, **a.model_dump())
    s.add(i)
    s.flush()
    return i


def mediaigeny(s: Session, f: Felhasznalo, rendezveny_id: int, a: MediaigenyAdatok) -> Mediaigeny:
    r = _szerkesztheto(s, f, rendezveny_id)
    m = Mediaigeny(rendezveny_id=r.id, allapot=M.varakozik, **a.model_dump())
    s.add(m)
    s.flush()
    return m


def _kommunikacios(f: Felhasznalo) -> None:
    if not f.van_szerepe(Szerep.kommunikacio):
        raise Problema(403, "A médiaigényeket a kommunikációs munkatársak kezelik.")


def feladatlista(s: Session, f: Felhasznalo, allapot: M | None) -> list[Mediaigeny]:
    """REQ-030: a jóváhagyott rendezvények médiaigényei, határidő szerint."""
    _kommunikacios(f)
    q = select(Mediaigeny).join(Rendezveny).where(Rendezveny.allapot == Allapot.jovahagyott)
    if allapot:
        q = q.where(Mediaigeny.allapot == allapot)
    return list(s.scalars(q.order_by(Mediaigeny.hatarido, Mediaigeny.id)))


class MediaMuvelet(enum.StrEnum):
    befogadas = "befogadas"
    elutasitas = "elutasitas"
    lezaras = "lezaras"


MEDIA_ATMENETEK = {
    (M.varakozik, MediaMuvelet.befogadas): M.befogadva,
    (M.varakozik, MediaMuvelet.elutasitas): M.elutasitva,
    (M.befogadva, MediaMuvelet.lezaras): M.lezarva,
}


def media_muvelet(
    s: Session, f: Felhasznalo, mediaigeny_id: int, muvelet: MediaMuvelet, indoklas: str | None
) -> Mediaigeny:
    """REQ-031: befogadás, elutasítás indoklással, lezárás."""
    _kommunikacios(f)
    m = s.get(Mediaigeny, mediaigeny_id)
    if m is None or m.rendezveny.allapot != Allapot.jovahagyott:
        raise Problema(404, "Nincs ilyen médiaigény a feladatlistán.")
    if muvelet == MediaMuvelet.elutasitas and not indoklas:
        raise Problema(
            422, "Az elutasításhoz indoklás kell.", [{"mezo": "indoklas", "uzenet": "kötelező mező"}]
        )
    uj = MEDIA_ATMENETEK.get((m.allapot, muvelet))
    if uj is None:
        raise Problema(409, f"„{muvelet.value}” nem megengedett „{m.allapot.value}” állapotban.")
    m.allapot = uj
    if muvelet == MediaMuvelet.elutasitas:
        m.indoklas = indoklas
    s.flush()
    return m
