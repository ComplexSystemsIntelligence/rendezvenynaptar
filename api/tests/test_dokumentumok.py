"""Háttérdokumentumok (REQ-207, SPEC 003): bárki feltölthet, csak bejelentkezve látható."""

import pytest

from app.modulok.dokumentumok import service

PDF = b"%PDF-1.7\n1 0 obj\n<<>>\nendobj\n"
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32


def _feltolt(k, rid, nev="program.pdf", tartalom=PDF, mime="application/pdf"):
    return k.post(f"/api/rendezvenyek/{rid}/dokumentumok", files={"fajl": (nev, tartalom, mime)})


def test_req207_barki_feltolthet_es_az_adatlapon_latszik(sz, rendezveny, tar):
    rid = rendezveny("kozzetett")
    r = _feltolt(sz.kliens(sz.munkatars), rid, "Meghívó – végleges.pdf")
    assert r.status_code == 201, r.text
    d = r.json()
    assert d["fajlnev"] == "Meghívó – végleges.pdf" and d["meret"] == len(PDF)
    assert d["tipus"] == "application/pdf" and d["feltoltotte"] == "Munkatárs Mária"
    adatlap = sz.kliens(sz.gtk_szervezo).get(f"/api/rendezvenyek/{rid}").json()
    assert [x["id"] for x in adatlap["dokumentumok"]] == [d["id"]]


def test_req207_letoltes_mellekletkent_eredeti_tartalommal(sz, rendezveny, tar):
    rid = rendezveny()
    did = _feltolt(sz.kliens(sz.munkatars), rid, "Meghívó.pdf").json()["id"]
    r = sz.kliens(sz.gtk_szervezo).get(f"/api/dokumentumok/{did}")
    assert r.status_code == 200 and r.content == PDF
    assert r.headers["content-type"] == "application/pdf"
    assert r.headers["content-disposition"] == "attachment; filename*=UTF-8''Megh%C3%ADv%C3%B3.pdf"
    assert r.headers["x-content-type-options"] == "nosniff"


def test_ac207a_nyilvanosan_nem_erheto_el(sz, rendezveny, tar):
    """AC-207a (REQ-207)."""
    rid = rendezveny("kozzetett")
    did = _feltolt(sz.kliens(sz.munkatars), rid).json()["id"]
    latogato = sz.kliens(None)
    assert latogato.get(f"/api/dokumentumok/{did}").status_code == 401
    assert "dokumentum" not in latogato.get("/api/public/events").text
    assert "program.pdf" not in latogato.get("/api/public/events.ics").text


@pytest.mark.parametrize(
    ("nev", "tartalom", "ok"),
    [
        ("virus.exe", b"MZ\x90\x00", "csak PDF"),
        ("alcazott.pdf", b"MZ\x90\x00", "nem felel meg"),
        ("kep.png", b"%PDF-1.7", "nem felel meg"),
        ("ures.pdf", b"", "üres"),
        ("kiterjesztes_nelkul", PDF, "csak PDF"),
        ("oldal.html", b"<script>alert(1)</script>", "csak PDF"),
    ],
)
def test_ac207b_nem_engedelyezett_tipus(sz, rendezveny, tar, nev, tartalom, ok):
    """AC-207b (REQ-207): elutasítás és az ok megnevezése."""
    rid = rendezveny()
    r = _feltolt(sz.kliens(sz.munkatars), rid, nev, tartalom, "application/octet-stream")
    assert r.status_code == 422
    [hiba] = r.json()["hibak"]
    assert hiba["mezo"] == "fajl" and ok in hiba["uzenet"]


def test_ac207b_tul_nagy_fajl(sz, rendezveny, tar, monkeypatch):
    """AC-207b (REQ-207): a korlátot a teszt idejére 1 KB-ra csökkentjük, hogy ne kelljen 20 MB."""
    monkeypatch.setattr(service, "LEGNAGYOBB", 1024)
    rid = rendezveny()
    r = _feltolt(sz.kliens(sz.munkatars), rid, tartalom=PDF + b"0" * 2000)
    assert r.status_code == 422 and "20 MB" in r.json()["hibak"][0]["uzenet"]
    assert list(tar.gyoker.iterdir()) == [], "elutasított fájl nem marad a tárban"


def test_req207_kep_feltoltheto(sz, rendezveny, tar):
    rid = rendezveny()
    assert (
        _feltolt(sz.kliens(sz.munkatars), rid, "plakat.PNG", PNG, "image/png").json()["tipus"] == "image/png"
    )


def test_req207_torles_a_tarbol_is(sz, rendezveny, tar):
    rid = rendezveny()
    did = _feltolt(sz.kliens(sz.munkatars), rid).json()["id"]
    assert len(list(tar.gyoker.iterdir())) == 1
    assert sz.kliens(sz.gtk_szervezo).delete(f"/api/dokumentumok/{did}").status_code == 204
    assert list(tar.gyoker.iterdir()) == []
    assert sz.kliens(sz.munkatars).get(f"/api/dokumentumok/{did}").status_code == 404


def test_req202_feltoltes_es_torles_naplozott(sz, rendezveny, tar):
    rid = rendezveny()
    did = _feltolt(sz.kliens(sz.munkatars), rid).json()["id"]
    sz.kliens(sz.gtk_szervezo).delete(f"/api/dokumentumok/{did}")
    naplo = sz.kliens(sz.munkatars).get(f"/api/rendezvenyek/{rid}/naplo").json()
    assert [(n["felhasznalo"], n["mezok"], n["megjegyzes"]) for n in naplo] == [
        ("Munkatárs Mária", ["dokumentumok"], "feltöltve: program.pdf"),
        ("GTK Gábor", ["dokumentumok"], "törölve: program.pdf"),
    ]


def test_utvonal_manipulacio_a_fajlnevben_artalmatlan(sz, rendezveny, tar):
    rid = rendezveny()
    d = _feltolt(sz.kliens(sz.munkatars), rid, "../../etc/passwd.pdf").json()
    assert "/" not in d["fajlnev"]
    [fajl] = tar.gyoker.iterdir()
    assert fajl.parent == tar.gyoker and fajl.name.isalnum()


def test_k13_egysegen_belulihez_is_barki_hozzafer(sz, rendezveny, tar):
    rid = rendezveny(lathatosag="egysegen_beluli")
    did = _feltolt(sz.kliens(sz.egysegazda), rid).json()["id"]
    assert sz.kliens(sz.munkatars).get(f"/api/dokumentumok/{did}").status_code == 200
    assert _feltolt(sz.kliens(sz.munkatars), rid).status_code == 201
    assert sz.kliens(None).get(f"/api/dokumentumok/{did}").status_code == 401


def test_lemondotthoz_nem_toltheto_fel(sz, rendezveny, tar):
    rid = rendezveny("lemondott")
    assert _feltolt(sz.kliens(sz.munkatars), rid).status_code == 409
