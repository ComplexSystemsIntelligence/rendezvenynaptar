"""A rendezvények üzleti szabályai: rögzítés, láthatóság, módosítás, ütközésfigyelés.

ADR-0006 (közös karbantartás): bármely bejelentkezett munkatárs létrehozhat és módosíthat rendezvényt
(REQ-201, REQ-202); a felelősséget a napló adja, nem a szerepkör."""

from datetime import UTC, datetime, time, timedelta

from sqlalchemy import Select, or_, select
from sqlalchemy.orm import Session

from app.hibak import Problema
from app.modulok.jogosultsag.models import Egyseg, Felhasznalo
from app.modulok.munkafolyamat.models import NaploBejegyzes
from app.modulok.rendezvenyek.models import Allapot, Campus, Felelos, Lathatosag, Rendezveny, Tema
from app.modulok.rendezvenyek.schemas import RendezvenyAdatok, RendezvenyModositas
from app.sema import BUDAPEST

NYILVANOSAN_LATHATO = (Allapot.kozzetett, Allapot.lemondott)


def _egyseg(s: Session, egyseg_id: int) -> Egyseg:
    e = s.get(Egyseg, egyseg_id)
    if e is None:
        raise Problema(
            422, "Ismeretlen szervezeti egység.", [{"mezo": "egyseg_id", "uzenet": "nincs ilyen egység"}]
        )
    return e


def _cimkek(s: Session, modell: type[Tema] | type[Campus], idk: list[int], mezo: str) -> list:
    talalt = list(s.scalars(select(modell).where(modell.id.in_(set(idk)))))
    if len(talalt) != len(set(idk)):
        raise Problema(
            422, "Ismeretlen azonosító.", [{"mezo": mezo, "uzenet": "ismeretlen érték a listában"}]
        )
    return talalt


def letrehoz(s: Session, f: Felhasznalo, adatok: RendezvenyAdatok) -> Rendezveny:
    """REQ-001…005, REQ-201, REQ-204, REQ-205: piszkozat bármely munkatárstól, bármely egység nevében."""
    _egyseg(s, adatok.egyseg_id)
    mezok = adatok.model_dump(exclude={"felelosok", "tema_idk", "campus_idk"})
    r = Rendezveny(**mezok, allapot=Allapot.piszkozat, letrehozo_id=f.id)
    r.felelosok = [Felelos(nev=fe.nev, email=str(fe.email)) for fe in adatok.felelosok]
    r.temak = _cimkek(s, Tema, adatok.tema_idk, "tema_idk")
    r.campusok = _cimkek(s, Campus, adatok.campus_idk, "campus_idk")
    s.add(r)
    s.flush()
    return r


def lathato(f: Felhasznalo | None, r: Rendezveny) -> bool:
    """REQ-042 közös karbantartás mellett (ADR-0006, K-13):

    - bejelentkezett munkatárs minden állapotban látja a nyilvános és az egyetemi rendezvényeket;
      az egységen belülieket csak az egység tagjai;
    - látogató: a nyilvános, közzétett (vagy közzététel után lemondott) rendezvényeket."""
    if f is not None:
        return r.lathatosag != Lathatosag.egysegen_beluli or r.egyseg_id in f.egysegei()
    return (
        r.lathatosag == Lathatosag.nyilvanos and r.allapot in NYILVANOSAN_LATHATO and r.kozzeteve is not None
    )


def lekerdez(s: Session, f: Felhasznalo | None, rendezveny_id: int) -> Rendezveny:
    """404 akkor is, ha létezik, de a felhasználó nem láthatja – így a létezése sem szivárog ki."""
    r = s.get(Rendezveny, rendezveny_id)
    if r is None or not lathato(f, r):
        raise Problema(404, "Nincs ilyen rendezvény, vagy nem látható.")
    return r


def lathato_lekerdezes(f: Felhasznalo) -> Select:
    """A lathato() szabálya SQL-ben, hogy a lista ne a memóriában szűrjön (NFR-01)."""
    feltetel = Rendezveny.lathatosag != Lathatosag.egysegen_beluli
    if egysegek := f.egysegei():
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
    """REQ-202: bármely munkatárs módosíthatja, ami számára látható; minden módosítás a naplóba kerül.
    Lemondott rendezvény nem módosítható (409)."""
    r = lekerdez(s, f, rendezveny_id)
    valtozas = adatok.model_dump(exclude_unset=True)
    if r.allapot == Allapot.lemondott:
        raise Problema(409, "Lemondott rendezvény nem módosítható.")
    kezdes = valtozas.get("kezdes", r.kezdes)
    befejezes = valtozas.get("befejezes", r.befejezes)
    if befejezes <= kezdes:  # REQ-003 a meglévő és az új időpont együttesére
        raise Problema(
            422,
            "Érvénytelen időpontok.",
            [{"mezo": "befejezes", "uzenet": "a befejezésnek később kell lennie a kezdésnél"}],
        )
    if "egyseg_id" in valtozas:
        _egyseg(s, valtozas["egyseg_id"])
    felelosok = valtozas.pop("felelosok", None)
    tema_idk = valtozas.pop("tema_idk", None)
    campus_idk = valtozas.pop("campus_idk", None)
    # A naplóba csak a ténylegesen megváltozott mezők kerülnek (a felület a teljes űrlapot küldi).
    mezok = [m for m, ertek in valtozas.items() if getattr(r, m) != ertek]
    for mezo, ertek in valtozas.items():
        setattr(r, mezo, ertek)
    if felelosok is not None:
        uj = [(fe["nev"], str(fe["email"])) for fe in felelosok]
        if uj != [(fe.nev, fe.email) for fe in r.felelosok]:
            mezok.append("felelosok")
            r.felelosok = [Felelos(nev=nev, email=email) for nev, email in uj]
    if tema_idk is not None:
        if set(tema_idk) != {t.id for t in r.temak}:
            mezok.append("tema_idk")
        r.temak = _cimkek(s, Tema, tema_idk, "tema_idk")
    if campus_idk is not None:
        if set(campus_idk) != {c.id for c in r.campusok}:
            mezok.append("campus_idk")
        r.campusok = _cimkek(s, Campus, campus_idk, "campus_idk")
    mezok.sort()
    if mezok:
        r.modosito_id, r.modositva = f.id, datetime.now(UTC)
        s.add(
            NaploBejegyzes(
                rendezveny_id=r.id,
                felhasznalo_id=f.id,
                regi_allapot=r.allapot,
                uj_allapot=r.allapot,
                mezok=mezok,
            )
        )
    s.flush()
    s.refresh(r)
    return r


def figyelmeztetesek(s: Session, r: Rendezveny) -> list[str]:
    """REQ-005: ugyanazon a napon (Europe/Budapest) ugyanannak a karnak másik közzétett, kiemelt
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
            Rendezveny.allapot == Allapot.kozzetett,
            Rendezveny.kezdes >= tol,
            Rendezveny.kezdes < ig,
        )
    ).all()
    return [f"Ütközés: ugyanezen a napon a kar kiemelt rendezvénye: {u.cim}" for u in utkozok]


def temak(s: Session) -> list[Tema]:
    return list(s.scalars(select(Tema).order_by(Tema.nev)))


def campusok(s: Session) -> list[Campus]:
    return list(s.scalars(select(Campus).order_by(Campus.nev)))
