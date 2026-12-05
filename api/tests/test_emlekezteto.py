"""REQ-026, AC-026a: emlékeztető N munkanap után, beküldésenként egyszer (SPEC 002)."""

from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app import db
from app.ertesites import KimenoSorErtesito
from app.modellek import KimenoErtesites, NaploBejegyzes
from app.munkas import emlekeztet, munkanapok
from app.sema import BUDAPEST

HETFO = datetime(2027, 5, 3, 10, 0, tzinfo=BUDAPEST)


def _futtat(n, nap, ora=9):
    with Session(db.motor()) as s:
        db_ = emlekeztet(s, KimenoSorErtesito(s), n, datetime(2027, 5, nap, ora, 0, tzinfo=BUDAPEST))
        s.commit()
    return db_


def test_munkanapok_hetvege_nelkul():
    assert munkanapok(HETFO.date(), datetime(2027, 5, 10).date()) == 5


def test_ac026a_harom_munkanap_utan_egyszer(sz, rendezveny):
    rid = rendezveny("bekuldott")
    sz.s.execute(update(NaploBejegyzes).where(NaploBejegyzes.rendezveny_id == rid).values(idopont=HETFO))
    sz.s.commit()
    assert _futtat(3, 6) == 0, "csütörtökön még csak 3 munkanap telt el"
    assert _futtat(3, 7) == 1, "pénteken már 4"
    assert _futtat(3, 8) == 0, "szombaton nem megy újra"
    [sor] = sz.s.scalars(select(KimenoErtesites).where(KimenoErtesites.targy.startswith("Emlékeztető"))).all()
    assert sor.cimzettek == ["gazda@teszt.hu", "jovahagyo@teszt.hu"]
    assert sor.targy.startswith("Emlékeztető: döntésre vár")


def test_req026_ujrakuldes_utan_uj_emlekezteto_jarhat(sz, rendezveny):
    rid = rendezveny("bekuldott")
    sz.s.execute(update(NaploBejegyzes).where(NaploBejegyzes.rendezveny_id == rid).values(idopont=HETFO))
    sz.s.commit()
    assert _futtat(3, 7) == 1
    sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/visszavonas")
    sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/bekuldes")
    assert _futtat(3, 7) == 0, "a friss beküldés még nem régi"


def test_req026_dontes_utan_nincs_emlekezteto(sz, rendezveny):
    rid = rendezveny("jovahagyott")
    sz.s.execute(update(NaploBejegyzes).where(NaploBejegyzes.rendezveny_id == rid).values(idopont=HETFO))
    sz.s.commit()
    assert _futtat(3, 14) == 0


def test_k03_alapertelmezes_harom_munkanap(monkeypatch):
    """K-03 eldöntve: 3 munkanap az alapérték; 0 kikapcsolja."""
    from app import config

    monkeypatch.delenv("EMLEKEZTETO_MUNKANAP", raising=False)
    assert config.betolt().emlekezteto_munkanap == 3
    monkeypatch.setenv("EMLEKEZTETO_MUNKANAP", "0")
    assert config.betolt().emlekezteto_munkanap is None
