"""A rendezvények üzleti szabályai: rögzítés, láthatóság, módosítás, ütközésfigyelés."""

from datetime import datetime, time, timedelta

from sqlalchemy import Select, or_, select
from sqlalchemy.orm import Session

from app.hibak import Problema
from app.modulok.jogosultsag.models import Egyseg, Felhasznalo, Szerep
from app.modulok.jogosultsag.service import megkovetel
from app.modulok.rendezvenyek.models import Allapot, Felelos, Lathatosag, Rendezveny, RendezvenyTipus
from app.modulok.rendezvenyek.schemas import RendezvenyAdatok, RendezvenyModositas
from app.sema import BUDAPEST

KOZZETETT = (Allapot.jovahagyott, Allapot.lemondott)
# Beküldött (és – a K-05 döntéséig, REQ-028 – jóváhagyott) állapotban csak ez módosítható (REQ-022)
CSAK_MEGJEGYZES = (Allapot.bekuldott, Allapot.jovahagyott)
SZERKESZTHETO = (Allapot.piszkozat, Allapot.visszakuldott)


def _egyseg(s: Session, egyseg_id: int) -> Egyseg:
    e = s.get(Egyseg, egyseg_id)
    if e is None:
        raise Problema(
            422, "Ismeretlen szervezeti egység.", [{"mezo": "egyseg_id", "uzenet": "nincs ilyen egység"}]
        )
    return e


def _tipus(s: Session, tipus_id: int) -> None:
    if s.get(RendezvenyTipus, tipus_id) is None:
        raise Problema(
            422, "Ismeretlen rendezvénytípus.", [{"mezo": "tipus_id", "uzenet": "nincs ilyen típus"}]
        )


def letrehoz(s: Session, f: Felhasznalo, adatok: RendezvenyAdatok) -> Rendezveny:
    """REQ-001…003, REQ-006: piszkozat létrehozása; csak az egység szervezője teheti (NFR-04)."""
    _egyseg(s, adatok.egyseg_id)
    _tipus(s, adatok.tipus_id)
    megkovetel(f, adatok.egyseg_id, Szerep.szervezo)
    mezok = adatok.model_dump(exclude={"felelosok"})
    r = Rendezveny(**mezok, allapot=Allapot.piszkozat, letrehozo_id=f.id)
    r.felelosok = [Felelos(nev=fe.nev, email=str(fe.email)) for fe in adatok.felelosok]
    s.add(r)
    s.flush()
    return r


def lathato(f: Felhasznalo | None, r: Rendezveny) -> bool:
    """REQ-042: ki láthatja a rendezvényt.

    - az egység tagjai (bármely szerepkör) minden állapotban látják;
    - közzétett (jóváhagyott vagy lemondott) állapotban: nyilvános – mindenki,
      egyetemi – minden bejelentkezett munkatárs, egységen belüli – csak az egység tagjai."""
    if f is not None and r.egyseg_id in f.egysegei():
        return True
    if r.allapot not in KOZZETETT:
        return False
    if r.lathatosag == Lathatosag.nyilvanos:
        return True
    return r.lathatosag == Lathatosag.egyetemi and f is not None


def lekerdez(s: Session, f: Felhasznalo | None, rendezveny_id: int) -> Rendezveny:
    """404 akkor is, ha létezik, de a felhasználó nem láthatja – így a létezése sem szivárog ki."""
    r = s.get(Rendezveny, rendezveny_id)
    if r is None or not lathato(f, r):
        raise Problema(404, "Nincs ilyen rendezvény, vagy nem látható.")
    return r


def lathato_lekerdezes(f: Felhasznalo) -> Select:
    """A lathato() szabálya SQL-ben, hogy a lista ne a memóriában szűrjön (NFR-01)."""
    feltetel = (Rendezveny.allapot.in_(KOZZETETT)) & (
        Rendezveny.lathatosag.in_((Lathatosag.nyilvanos, Lathatosag.egyetemi))
    )
    egysegek = f.egysegei()
    if egysegek:
        feltetel = or_(feltetel, Rendezveny.egyseg_id.in_(egysegek))
    return select(Rendezveny).where(feltetel)


def lista(s: Session, f: Felhasznalo, allapot: Allapot | None, egyseg: int | None) -> list[Rendezveny]:
    q = lathato_lekerdezes(f)
    if allapot:
        q = q.where(Rendezveny.allapot == allapot)
    if egyseg:
        q = q.where(Rendezveny.egyseg_id == egyseg)
    return list(s.scalars(q.order_by(Rendezveny.kezdes)))


def modosit(s: Session, f: Felhasznalo, rendezveny_id: int, adatok: RendezvenyModositas) -> Rendezveny:
    """REQ-022: beküldött állapotban csak a megjegyzés módosítható; a lemondott nem módosítható."""
    r = lekerdez(s, f, rendezveny_id)
    megkovetel(f, r.egyseg_id, Szerep.szervezo)
    valtozas = adatok.model_dump(exclude_unset=True)
    if r.allapot == Allapot.lemondott:
        raise Problema(409, "Lemondott rendezvény nem módosítható.")
    if r.allapot in CSAK_MEGJEGYZES and set(valtozas) - {"megjegyzes"}:
        raise Problema(
            409,
            f"„{r.allapot.value}” állapotban csak a megjegyzés módosítható; "
            "más változtatáshoz előbb vond vissza a beküldést.",
        )
    kezdes = valtozas.get("kezdes", r.kezdes)
    befejezes = valtozas.get("befejezes", r.befejezes)
    if befejezes <= kezdes:  # REQ-003 a meglévő és az új időpont együttesére
        raise Problema(
            422,
            "Érvénytelen időpontok.",
            [{"mezo": "befejezes", "uzenet": "a befejezésnek később kell lennie a kezdésnél"}],
        )
    if valtozas.get("tipus_id") is not None:
        _tipus(s, valtozas["tipus_id"])
    felelosok = valtozas.pop("felelosok", None)
    for mezo, ertek in valtozas.items():
        setattr(r, mezo, ertek)
    if felelosok is not None:
        r.felelosok = [Felelos(nev=fe["nev"], email=str(fe["email"])) for fe in felelosok]
    s.flush()
    return r


def figyelmeztetesek(s: Session, r: Rendezveny) -> list[str]:
    """REQ-005: ugyanazon a napon (Europe/Budapest) ugyanannak a karnak másik jóváhagyott, kiemelt
    rendezvénye – figyelmeztetés, de nem akadály. Hogy mi „kiemelt”, a K-04 dönti el."""
    if not r.kiemelt or not r.egyseg.kar:
        return []
    nap = r.kezdes.astimezone(BUDAPEST).date()
    tol = datetime.combine(nap, time.min, BUDAPEST)
    ig = tol + timedelta(days=1)
    utkozok = s.scalars(
        select(Rendezveny)
        .join(Egyseg)
        .where(
            Egyseg.kar == r.egyseg.kar,
            Rendezveny.id != r.id,
            Rendezveny.kiemelt.is_(True),
            Rendezveny.allapot == Allapot.jovahagyott,
            Rendezveny.kezdes >= tol,
            Rendezveny.kezdes < ig,
        )
    ).all()
    return [f"Ütközés: ugyanezen a napon a kar kiemelt rendezvénye: {u.cim}" for u in utkozok]
