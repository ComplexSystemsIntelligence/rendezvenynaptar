"""Teendő-emlékeztetők (K-11, REQ-211): a rendezvények teendőinek határideje előtt a felelősöknek."""

from datetime import date

from app.ertesites import MemoriaErtesito
from app.modulok.ertesites.models import TeendoEmlekezteto
from app.munkas import emlekeztetok

# 2027. május 3. hétfő; 3 munkanappal előtte: április 28. (szerda), mert május 1. szombat
HATARIDO = "2027-05-03"


def _teendo(k, rid, **fel):
    adat = {
        "tipus": "technika",
        "leiras": "Projektor",
        "felelos_nev": "Technikus Tamás",
        "hatarido": HATARIDO,
    }
    adat.update(fel)
    assert k.post(f"/api/rendezvenyek/{rid}/igenyek", json=adat).status_code == 201


def test_req211_harom_munkanapon_belul_egy_level_a_felelosoknek(sz, rendezveny, s):
    """REQ-211: a 3 munkanapon belül esedékes teendőkről rendezvényenként egy levél a felelősöknek."""
    rid = rendezveny()
    k = sz.kliens(sz.szervezo)
    _teendo(k, rid)
    _teendo(k, rid, tipus="ellatas", leiras="Kávé 40 főre", hatarido="2027-05-04")
    _teendo(k, rid, leiras="Hangosítás", hatarido="2027-05-20")  # még messze van
    m = MemoriaErtesito()
    assert emlekeztetok(s, m, date(2027, 4, 28), 3) == 1  # május 4. ápr. 28-tól 4 munkanap
    assert emlekeztetok(s, m, date(2027, 4, 29), 3) == 1  # másnap a május 4-i is belefér
    s.commit()
    (cimzettek, targy, szoveg), (_, _, szoveg2) = m.kuldott
    assert cimzettek == ["szervezo@teszt.hu"] and targy == "Közelgő teendők: Nyílt nap"
    assert "2027.05.03.: technika – Projektor (felelős: Technikus Tamás)" in szoveg
    assert "Kávé 40 főre" in szoveg2 and "Hangosítás" not in szoveg + szoveg2


def test_req211_teendonkent_egyszer_hataridomodositaskor_ujra(sz, rendezveny, s):
    """REQ-211: ugyanarról a teendőről és határidőről csak egyszer; új határidőre újra."""
    rid = rendezveny()
    _teendo(sz.kliens(sz.szervezo), rid)
    m = MemoriaErtesito()
    assert emlekeztetok(s, m, date(2027, 4, 30), 3) == 1
    s.commit()
    assert emlekeztetok(s, m, date(2027, 5, 3), 3) == 0
    s.query(TeendoEmlekezteto).one()  # pontosan egy feljegyzés
    from app.modulok.igenyek.models import SzervezesiIgeny

    s.query(SzervezesiIgeny).one().hatarido = date(2027, 5, 6)
    s.commit()
    assert emlekeztetok(s, m, date(2027, 5, 3), 3) == 1
    assert len(m.kuldott) == 2


def test_req211_lemondott_es_lejart_teendorol_nincs_emlekezteto(sz, rendezveny, s):
    """REQ-211: lemondott rendezvény és már lejárt határidő után nem megy emlékeztető."""
    lemondott = rendezveny()
    _teendo(sz.kliens(sz.szervezo), lemondott)
    assert sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{lemondott}/lemondas").status_code == 200
    elo = rendezveny()
    _teendo(sz.kliens(sz.szervezo), elo, hatarido="2027-04-01")
    m = MemoriaErtesito()
    assert emlekeztetok(s, m, date(2027, 4, 29), 3) == 0
    assert m.kuldott == []


def test_req211_munkaszuneti_napokkal_szamol(sz, rendezveny, s):
    """REQ-211, REQ-209: a munkanapokat a munkaszüneti napokkal számolja (2027. december 24–26. szünnap)."""
    rid = rendezveny()
    _teendo(sz.kliens(sz.szervezo), rid, hatarido="2027-12-28")  # kedd
    m = MemoriaErtesito()
    # dec. 22. (szerda) → 23., 27., 28.: 3 munkanap (24. péntek szünnap, 25–26. hétvége)
    assert emlekeztetok(s, m, date(2027, 12, 21), 3) == 0
    assert emlekeztetok(s, m, date(2027, 12, 22), 3) == 1


def test_req211_felelos_nelkuli_rendezveny_kimarad(sz, rendezveny, s):
    """REQ-211: ha a rendezvénynek nincs felelőse, nem megy levél (és a következő futás újra megpróbálja)."""
    from app.modulok.rendezvenyek.models import Felelos

    rid = rendezveny()
    _teendo(sz.kliens(sz.szervezo), rid)
    s.query(Felelos).filter_by(rendezveny_id=rid).delete()
    s.commit()
    m = MemoriaErtesito()
    assert emlekeztetok(s, m, date(2027, 4, 30), 3) == 0 and m.kuldott == []
