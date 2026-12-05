"""7. lépés: ütközésfigyelés kiemelt rendezvényekre (REQ-005)."""

from tests.conftest import adatok


def test_ac005a_figyelmeztet_de_ment(sz, rendezveny):
    """AC-005a: a kar jóváhagyott kiemelt rendezvénye május 10-én; ugyanarra a napra másik kiemelt."""
    rendezveny("jovahagyott", cim="Dékáni évnyitó", kiemelt=True)
    k = sz.kliens(sz.szervezo)
    r = k.post(
        "/api/rendezvenyek",
        json=adatok(
            sz.ttk.id,
            cim="Kutatók éjszakája",
            kiemelt=True,
            kezdes="2027-05-10T18:00:00+02:00",
            befejezes="2027-05-10T23:00:00+02:00",
        ),
    )
    assert r.status_code == 201
    assert r.json()["figyelmeztetesek"] == [
        "Ütközés: ugyanezen a napon a kar kiemelt rendezvénye: Dékáni évnyitó"
    ]


def test_req005_ugyanannak_a_karnak_masik_egysege_is_utkozik(sz, rendezveny):
    rendezveny("jovahagyott", kiemelt=True)
    from app.modellek import Szerep, Szerepkor

    sz.s.add(Szerepkor(felhasznalo_id=sz.szervezo.id, egyseg_id=sz.mik2.id, szerep=Szerep.szervezo))
    sz.s.commit()
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(sz.mik2.id, kiemelt=True))
    assert len(r.json()["figyelmeztetesek"]) == 1


def test_req005_mas_kar_nem_utkozik(sz, rendezveny):
    rendezveny("jovahagyott", kiemelt=True)
    r = sz.kliens(sz.gtk_szervezo).post("/api/rendezvenyek", json=adatok(sz.gtk.id, kiemelt=True))
    assert r.json()["figyelmeztetesek"] == []


def test_req005_csak_jovahagyott_es_kiemelt_szamit(sz, rendezveny):
    rendezveny("bekuldott", kiemelt=True)
    rendezveny("jovahagyott", kiemelt=False)
    r = sz.kliens(sz.szervezo).post("/api/rendezvenyek", json=adatok(sz.ttk.id, kiemelt=True))
    assert r.json()["figyelmeztetesek"] == []


def test_req005_mas_nap_nem_utkozik_budapesti_ido_szerint(sz, rendezveny):
    """23:30 UTC május 10-én = május 11. 01:30 Budapesten: már másik nap."""
    rendezveny("jovahagyott", kiemelt=True)
    r = sz.kliens(sz.szervezo).post(
        "/api/rendezvenyek",
        json=adatok(sz.ttk.id, kiemelt=True, kezdes="2027-05-10T23:30:00Z", befejezes="2027-05-11T02:00:00Z"),
    )
    assert r.json()["figyelmeztetesek"] == []
