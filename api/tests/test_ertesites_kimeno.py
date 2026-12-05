"""SPEC 002: értesítések kimenő sorral (REQ-090, REQ-091, ADR-0005)."""

import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import db
from app.ertesites import KimenoSorErtesito
from app.modellek import KimenoErtesites
from app.modulok.jovahagyas import service
from app.modulok.jovahagyas.allapotgep import Muvelet
from app.munkas import kovetkezo_kiseres, kuld_fuggoket


def _sorok(s):
    s.expire_all()
    return s.scalars(select(KimenoErtesites).order_by(KimenoErtesites.id)).all()


def test_req090_bekuldes_a_kimeno_sorba_kerul(sz, rendezveny):
    rid = rendezveny()
    sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/bekuldes")
    [sor] = _sorok(sz.s)
    assert sor.cimzettek == ["jovahagyo@teszt.hu"] and sor.targy == "Jóváhagyásra vár: Nyílt nap"
    assert sor.elkuldve is None


def test_ac090a_visszagorgetett_tranzakcio_utan_nincs_ertesites(sz, rendezveny):
    rid = rendezveny()
    with Session(db.motor()) as s:
        f = s.get(type(sz.szervezo), sz.szervezo.id)
        service.vegrehajt(s, f, rid, Muvelet.bekuldes, KimenoSorErtesito(s))
        s.rollback()  # például egy későbbi hiba miatt
    assert sz.s.scalar(select(func.count()).select_from(KimenoErtesites)) == 0


class Kuldo:
    def __init__(self, hibak=0):
        self.hibak, self.kuldott = hibak, []

    def kuld(self, cimzettek, targy, szoveg):
        if self.hibak:
            self.hibak -= 1
            raise ConnectionError("smtp nem elérhető")
        self.kuldott.append((cimzettek, targy))


def test_ac090b_ujraprobalkozas_es_nincs_kettozes(sz, rendezveny, caplog):
    rid = rendezveny()
    sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/bekuldes")
    most = datetime.now(UTC)
    kuldo = Kuldo(hibak=1)
    with Session(db.motor()) as s:
        with caplog.at_level(logging.WARNING):
            assert kuld_fuggoket(s, kuldo, most) == 0
        s.commit()
    [sor] = _sorok(sz.s)
    assert sor.probalkozas == 1 and sor.hiba == "ConnectionError"
    assert "jovahagyo@teszt.hu" not in caplog.text, "REQ-091: címzett nem kerülhet a naplóba"
    with Session(db.motor()) as s:
        assert kuld_fuggoket(s, kuldo, most) == 0, "a várakozási idő előtt nem próbálkozik"
        assert kuld_fuggoket(s, kuldo, most + timedelta(minutes=2)) == 1
        s.commit()
    with Session(db.motor()) as s:
        assert kuld_fuggoket(s, kuldo, most + timedelta(hours=1)) == 0
    assert len(kuldo.kuldott) == 1


def test_req090_hat_probalkozas_utan_feladja(sz, rendezveny):
    rid = rendezveny()
    sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/bekuldes")
    kuldo = Kuldo(hibak=100)
    ido = datetime.now(UTC)
    for _ in range(10):
        with Session(db.motor()) as s:
            kuld_fuggoket(s, kuldo, ido)
            s.commit()
        ido += timedelta(hours=2)
    assert _sorok(sz.s)[0].probalkozas == 6


def test_exponencialis_varakozas():
    assert [kovetkezo_kiseres(n).seconds // 60 for n in range(1, 6)] == [1, 2, 4, 8, 16]


def test_ures_cimzettlista_nem_kerul_sorba(s):
    KimenoSorErtesito(s).kuld([], "x", "y")
    s.flush()
    assert s.scalar(select(func.count()).select_from(KimenoErtesites)) == 0
