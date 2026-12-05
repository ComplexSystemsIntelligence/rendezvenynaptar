"""SPEC 002: iCal-előfizetés (REQ-101…103, RFC 5545); szűrés témára és campusra (REQ-206)."""

from datetime import UTC, datetime

import pytest

from app.modulok.kozzetetel.ical import _hajtogat, _szoveg


def _ics(sz, **params):
    r = sz.kliens(None).get("/api/public/events.ics", params=params)
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/calendar")
    return r.text


def test_ac101a_ervenyes_naptar_utc_idopontokkal(sz, rendezveny, monkeypatch):
    from app.modulok.kozzetetel import service

    monkeypatch.setattr(
        service,
        "datetime",
        type("D", (), {"now": staticmethod(lambda tz=None: datetime(2027, 4, 15, tzinfo=UTC))}),
    )
    rid = rendezveny("kozzetett")
    t = _ics(sz)
    assert t.startswith("BEGIN:VCALENDAR\r\nVERSION:2.0\r\n") and t.endswith("END:VCALENDAR\r\n")
    assert f"UID:rendezveny-{rid}@rendezvenynaptar.uni-pannon.hu" in t  # REQ-102
    assert "DTSTART:20270510T080000Z" in t and "DTEND:20270510T120000Z" in t
    assert "STATUS:CONFIRMED" in t
    assert "CATEGORIES:Tudomány,Veszprém" in t  # témák, majd campusok (REQ-204, REQ-205)
    assert "Szervező Szilvia" not in t and "szervezo@teszt.hu" not in t  # NFR-03


def test_ac103a_lemondott_cancelled(sz, rendezveny, monkeypatch):
    from app.modulok.kozzetetel import service

    monkeypatch.setattr(
        service,
        "datetime",
        type("D", (), {"now": staticmethod(lambda tz=None: datetime(2027, 4, 15, tzinfo=UTC))}),
    )
    rid = rendezveny("kozzetett")
    sz.kliens(sz.szervezo).post(f"/api/rendezvenyek/{rid}/lemondas")
    assert "STATUS:CANCELLED" in _ics(sz)


def test_req101_szures_egysegre(sz, rendezveny):
    rendezveny("kozzetett")
    assert "BEGIN:VEVENT" not in _ics(sz, egyseg=sz.gtk.id)


@pytest.mark.db_nelkul
def test_rfc5545_kiiras_es_sortores():
    assert _szoveg("Kávé, tea; és\\más\nsor") == r"Kávé\, tea\; és\\más\nsor"
    sor = "SUMMARY:" + "Árvíztűrő tükörfúrógép " * 6
    hajtogatott = _hajtogat(sor).split("\r\n")
    assert all(len(r.encode("utf-8")) <= 75 for r in hajtogatott)
    assert all(r.startswith(" ") for r in hajtogatott[1:])
    assert "".join(r[1:] if i else r for i, r in enumerate(hajtogatott)) == sor


def test_req206_szures_temara_es_campusra(sz, rendezveny, monkeypatch):
    from app.modulok.kozzetetel import service

    monkeypatch.setattr(
        service,
        "datetime",
        type("D", (), {"now": staticmethod(lambda tz=None: datetime(2027, 4, 15, tzinfo=UTC))}),
    )
    rendezveny("kozzetett")
    assert "BEGIN:VEVENT" not in _ics(sz, tema=sz.tema["Sport"].id)
    assert "BEGIN:VEVENT" in _ics(sz, tema=[sz.tema["Sport"].id, sz.tema["Tudomány"].id])
    assert "BEGIN:VEVENT" not in _ics(sz, campus=sz.campus["Ajka"].id)


@pytest.mark.db_nelkul
def test_rfc5545_mutacios_teszt_tuleloi():
    """A mutációs tesztelés túlélőire írt esetek (12. modul)."""
    assert _szoveg("a\r\nb") == "a\\nb", "a CRLF egyetlen sortörés, nem kettő"
    assert _szoveg("a\rb") == "a\\nb"
    sor = "X" * 75
    assert _hajtogat(sor) == sor, "a pontosan 75 oktettes sort nem hajtogatjuk"
    assert _hajtogat(sor + "Y") == sor + "\r\n Y"
    assert _hajtogat(sor + "Z" * 74).count("\r\n") == 1, "a folytatósor is kitöltheti a 75 oktettet"
