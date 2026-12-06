"""Üzemeltetés (15. modul, SPEC 004): készenlét, strukturált napló, kérésazonosító, metrikák."""

import io
import json
import logging
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient
from sqlalchemy import text

from app import config, db, metrika, naplo
from app.modulok import allapot
from app.modulok.ertesites.models import KimenoErtesites
from app.munkas import LEGTOBB_PROBALKOZAS

TOKEN = "m" * 40
GYOKER = Path(__file__).resolve().parents[2]


# --- REQ-301: élő és kész -------------------------------------------------------------------------


def test_ready_kesz_ha_a_sema_a_kod_fejen_all(kliens):
    """REQ-301: elérhető adatbázis és naprakész séma mellett 200, a séma azonosítójával."""
    r = kliens.get("/api/ready")
    assert r.status_code == 200
    assert r.json() == {"allapot": "kesz", "adatbazis": "rendben", "sema": allapot.kod_feje()}


def test_ready_nem_kesz_ha_a_sema_lemaradt(kliens):
    """REQ-301: ha a migráció nem futott le, a példány nem fogad forgalmat (503), és megmondja, mire vár."""
    with db.motor().begin() as k:
        k.execute(text("UPDATE alembic_version SET version_num = '0005'"))
    try:
        r = kliens.get("/api/ready")
        assert r.status_code == 503
        assert r.json()["allapot"] == "nem_kesz"
        assert r.json()["sema"] == "0005" and r.json()["vart_sema"] == allapot.kod_feje()
    finally:
        with db.motor().begin() as k:
            k.execute(text("UPDATE alembic_version SET version_num = :v"), {"v": allapot.kod_feje()})


def test_ready_nem_kesz_ha_az_adatbazis_elerhetetlen(kliens, monkeypatch):
    """REQ-301: adatbázis-hibánál 503; a válaszban csak a hiba típusa, kapcsolati szöveg nincs."""
    from sqlalchemy import create_engine

    rossz = create_engine(
        "postgresql+psycopg://x:titkos-jelszo@127.0.0.1:1/nincs", connect_args={"connect_timeout": 1}
    )
    monkeypatch.setattr(db, "motor", lambda: rossz)
    r = kliens.get("/api/ready")
    assert r.status_code == 503
    assert r.json()["adatbazis"] == "elerhetetlen"
    assert "titkos-jelszo" not in r.text


def test_health_adatbazis_nelkul_is_el(kliens, monkeypatch):
    """REQ-301: az élő-ellenőrzés nem nyúl az adatbázishoz, így adatbázis-hiba nem indítja újra a példányt."""
    monkeypatch.setattr(db, "motor", lambda: (_ for _ in ()).throw(AssertionError("nem hívható")))
    assert kliens.get("/api/health").status_code == 200


# --- REQ-302: strukturált napló, kérésazonosító, személyes adat nélkül -------------------------------


@pytest.fixture
def naplosorok():
    """A gyökérnaplózóra JSON-formázóval írt sorok (a tesztben)."""
    puffer = io.StringIO()
    kezelo = logging.StreamHandler(puffer)
    kezelo.setFormatter(naplo.JsonFormazo())
    gyoker = logging.getLogger()
    gyoker.addHandler(kezelo)
    regi = gyoker.level
    gyoker.setLevel(logging.INFO)
    yield lambda: [json.loads(s) for s in puffer.getvalue().splitlines() if s]
    gyoker.removeHandler(kezelo)
    gyoker.setLevel(regi)


@pytest.mark.db_nelkul
def test_json_formazo_egy_sor_egy_objektum():
    """REQ-302: egy naplósor egy JSON-objektum; az extra mezők és a kérésazonosító benne vannak."""
    rekord = logging.LogRecord("rendezvenynaptar.x", logging.WARNING, __file__, 1, "%d hiba", (3,), None)
    rekord.utvonal = "/api/rendezvenyek"
    token = naplo.keres_azonosito.set("abcdef123456")
    try:
        sor = json.loads(naplo.JsonFormazo().format(rekord))
    finally:
        naplo.keres_azonosito.reset(token)
    assert sor["szint"] == "WARNING" and sor["uzenet"] == "3 hiba" and sor["naplozo"] == "rendezvenynaptar.x"
    assert sor["keres"] == "abcdef123456" and sor["utvonal"] == "/api/rendezvenyek"
    assert datetime.fromisoformat(sor["ido"]).tzinfo is not None


@pytest.mark.db_nelkul
def test_json_formazo_kivetellel():
    """REQ-302: kivételnél a veremkivonat a `kivetel` mezőbe kerül, a sor továbbra is egy JSON."""
    try:
        raise ValueError("rossz")
    except ValueError:
        import sys

        rekord = logging.LogRecord("x", logging.ERROR, __file__, 1, "hiba", None, sys.exc_info())
    sor = json.loads(naplo.JsonFormazo().format(rekord))
    assert "ValueError" in sor["kivetel"] and "keres" not in sor


@pytest.mark.db_nelkul
def test_beallit_json_es_szoveg(capsys):
    """REQ-302: NAPLO_FORMATUM=json soronként JSON-t ír a szabványos kimenetre, a szoveg olvashatót."""
    regi = logging.getLogger().handlers[:]
    try:
        naplo.beallit("json")
        logging.getLogger("proba").info("első")
        assert json.loads(capsys.readouterr().out)["uzenet"] == "első"
        naplo.beallit("szoveg", "WARNING")
        logging.getLogger("proba").warning("második")
        assert "WARNING proba: második" in capsys.readouterr().out
    finally:
        logging.getLogger().handlers[:] = regi


def test_keres_azonosito_a_valaszban_es_a_naploban(sz, naplosorok):
    """REQ-302: a kérésazonosító a válasz fejlécében és a hozzáférési naplósorban is ott van."""
    k = sz.kliens(sz.szervezo)
    r = k.get("/api/rendezvenyek/999999")
    azonosito = r.headers["x-request-id"]
    sor = [s for s in naplosorok() if s["naplozo"] == "rendezvenynaptar.hozzaferes"][-1]
    assert sor["keres"] == azonosito
    assert sor["utvonal"] == "/api/rendezvenyek/{rendezvenyId}" and sor["allapot"] == 404
    assert sor["ms"] >= 0


def test_ervenyes_kapott_azonositot_tovabbviszi_az_ervenytelent_lecsereli(kliens):
    """REQ-302: egy érvényes bejövő X-Request-ID marad; a hosszú vagy furcsa karakteres helyett új jön."""
    assert kliens.get("/api/health", headers={"X-Request-ID": "proxy-1234abcd"}).headers["x-request-id"] == (
        "proxy-1234abcd"
    )
    uj = kliens.get("/api/health", headers={"X-Request-ID": "<script>"}).headers["x-request-id"]
    assert uj != "<script>" and len(uj) == 32


def test_a_hozzaferesi_naploban_nincs_szemelyes_adat(sz, naplosorok):
    """REQ-302, NFR-03: lekérdezési paraméter (pl. e-mail-cím) és konkrét azonosító nem kerül a naplóba."""
    k = sz.kliens(None)
    k.get("/api/fejlesztoi/bejelentkezes", params={"email": "szervezo@teszt.hu"})
    k.get("/api/rendezvenyek/12345")
    # a tesztkliens (httpx) saját naplósorait kihagyjuk: az az alkalmazáson kívül fut
    sajat = [s for s in naplosorok() if s["naplozo"].startswith("rendezvenynaptar")]
    assert sajat
    szoveg = json.dumps(sajat, ensure_ascii=False)
    assert "szervezo@teszt.hu" not in szoveg and "12345" not in szoveg


def test_ismeretlen_utvonal_mintaja(kliens, naplosorok):
    """REQ-302: nem létező útvonalnál a minta „(ismeretlen)”, így a metrika címkéi nem szaporodnak."""
    kliens.get("/api/nincs-ilyen/42")
    sor = [s for s in naplosorok() if s["naplozo"] == "rendezvenynaptar.hozzaferes"][-1]
    assert sor["utvonal"] == naplo.ISMERETLEN_UTVONAL


def test_az_allapot_vegpontok_nem_naplozodnak(kliens, naplosorok):
    """REQ-302: a percenkénti health/ready hívások nem töltik meg a naplót."""
    kliens.get("/api/health")
    assert not [s for s in naplosorok() if s.get("utvonal") == "/api/health"]


# --- REQ-303: metrikák ---------------------------------------------------------------------------------


@pytest.fixture
def metrika_kliens(monkeypatch):
    """Alkalmazás METRIKA_TOKEN-nel."""
    monkeypatch.setenv("METRIKA_TOKEN", TOKEN)
    config.beallitasok.cache_clear()
    from app.main import letrehoz

    yield TestClient(letrehoz())
    config.beallitasok.cache_clear()


def test_metrikak_token_nelkul_nem_leteznek(kliens):
    """REQ-303: METRIKA_TOKEN nélkül a végpont nem létezik."""
    assert kliens.get("/api/metrics").status_code == 404


def test_metrikak_rossz_tokennel_401(metrika_kliens):
    """REQ-303: rossz vagy hiányzó tokennel 401."""
    assert metrika_kliens.get("/api/metrics").status_code == 401
    assert metrika_kliens.get("/api/metrics", headers={"Authorization": "Bearer rossz"}).status_code == 401


def test_metrikak_kerest_es_kimeno_sort_mutatnak(metrika_kliens, s):
    """REQ-303: a kérésmetrikák útvonalminta szerint, a kimenő sor állapota a lekérdezés pillanatában."""
    s.add(KimenoErtesites(cimzettek=["a@b.hu"], targy="t", szoveg="x"))
    s.commit()
    metrika_kliens.get("/api/public/events")
    r = metrika_kliens.get("/api/metrics", headers={"Authorization": f"Bearer {TOKEN}"})
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/plain")
    assert 'rn_keresek_total{modszer="GET",osztaly="2xx",utvonal="/api/public/events"}' in r.text
    assert 'rn_keres_ido_masodperc_bucket{le="0.5",utvonal="/api/public/events"}' in r.text
    assert "rn_kimeno_fuggo 1.0" in r.text
    assert "a@b.hu" not in r.text


def test_kimeno_sor_allapota(s):
    """REQ-303: függő darab, a legrégebbi kora és a végleg sikertelenek száma."""
    most = datetime.now(UTC)
    assert metrika.kimeno_sor_allapota(s, most) == (0, 0.0, 0)
    regi = KimenoErtesites(
        cimzettek=["a@b.hu"], targy="t", szoveg="x", letrehozva=most - timedelta(minutes=45)
    )
    uj = KimenoErtesites(cimzettek=["a@b.hu"], targy="t", szoveg="x", letrehozva=most - timedelta(minutes=1))
    kesz = KimenoErtesites(cimzettek=["a@b.hu"], targy="t", szoveg="x", elkuldve=most)
    feladott = KimenoErtesites(cimzettek=["a@b.hu"], targy="t", szoveg="x", probalkozas=LEGTOBB_PROBALKOZAS)
    s.add_all([regi, uj, kesz, feladott])
    s.commit()
    darab, kor, sikertelen = metrika.kimeno_sor_allapota(s, most)
    assert (darab, sikertelen) == (2, 1)
    assert kor == pytest.approx(45 * 60, abs=1)


@pytest.mark.db_nelkul
def test_allapot_osztaly():
    """REQ-303: az állapotkódokat osztályba soroljuk (2xx, 4xx, 5xx), hogy a címkék száma kicsi maradjon."""
    assert [metrika.allapot_osztaly(k) for k in (200, 204, 404, 429, 503)] == [
        "2xx",
        "2xx",
        "4xx",
        "4xx",
        "5xx",
    ]


@pytest.mark.db_nelkul
@pytest.mark.parametrize(
    ("valtozok", "uzenet"),
    [({"NAPLO_FORMATUM": "xml"}, "NAPLO_FORMATUM"), ({"METRIKA_TOKEN": "rovid"}, "METRIKA_TOKEN")],
)
def test_ervenytelen_uzemeltetesi_beallitas(monkeypatch, valtozok, uzenet):
    """REQ-302, REQ-303: ismeretlen naplóformátummal vagy rövid metrikatokennel az alkalmazás el sem indul."""
    for k, v in valtozok.items():
        monkeypatch.setenv(k, v)
    with pytest.raises(config.KonfiguraciosHiba, match=uzenet):
        config.betolt()


@pytest.mark.db_nelkul
def test_eles_alapertelmezes_json(monkeypatch):
    """REQ-302: élesben a napló alapértelmezésben JSON, fejlesztéskor olvasható szöveg."""
    monkeypatch.setenv("ENV", "eles")
    monkeypatch.setenv("AUTH_MODE", "oidc")
    monkeypatch.setenv("SECRET_KEY", "eles-titok-" + "x" * 30)
    for k in ("OIDC_KIADO", "OIDC_KLIENS", "OIDC_TITOK"):
        monkeypatch.setenv(k, "x")
    assert config.betolt().naplo_formatum == "json"
    monkeypatch.setenv("ENV", "fejlesztes")
    monkeypatch.setenv("AUTH_MODE", "fejlesztoi")
    assert config.betolt().naplo_formatum == "szoveg"


# --- REQ-304: riasztási szabályok ----------------------------------------------------------------------


@pytest.mark.db_nelkul
def test_riasztasok_csak_letezo_metrikakra_hivatkoznak():
    """REQ-304: minden riasztási szabály olyan metrikára épül, amelyet az alkalmazás valóban kiad, és
    minden szabálynak van összefoglalója és teendője (a docs/uzemeltetes.md megfelelő szakasza)."""
    szabalyok = yaml.safe_load((GYOKER / "uzemeltetes" / "riasztasok.yml").read_text(encoding="utf-8"))
    nevek = {"rn_keresek_total", "rn_keres_ido_masodperc_bucket", "up"} | {
        "rn_kimeno_fuggo",
        "rn_kimeno_legregebbi_masodperc",
        "rn_kimeno_vegleg_sikertelen",
    }
    kezikonyv = (GYOKER / "docs" / "uzemeltetes.md").read_text(encoding="utf-8")
    osszes = [sz for csoport in szabalyok["groups"] for sz in csoport["rules"]]
    assert len(osszes) >= 4

    for sz in osszes:
        hasznalt = set(re.findall(r"\b(rn_[a-z_]+|up)\b", sz["expr"]))
        assert hasznalt and hasznalt <= nevek, (sz["alert"], hasznalt - nevek)
        assert sz["annotations"]["summary"]
        assert sz["annotations"]["teendo"] in kezikonyv, sz["alert"]


@pytest.mark.db_nelkul
@pytest.mark.parametrize(
    ("kapott", "vart"),
    [
        ("postgres://u:j@h:5432/d", "postgresql+psycopg://u:j@h:5432/d"),
        ("postgresql://u:j@h/d", "postgresql+psycopg://u:j@h/d"),
        ("postgresql+psycopg://u:j@h/d", "postgresql+psycopg://u:j@h/d"),
    ],
)
def test_platform_adatbazis_cime(kapott, vart):
    """REQ-306: a felügyelt adatbázis `postgres://` címe a telepített psycopg meghajtóval működik."""
    assert config.sqlalchemy_cim(kapott) == vart


# --- REQ-308, REQ-309: éles telepítés egy virtuális gépen -----------------------------------------------


@pytest.fixture
def eles_compose():
    return yaml.safe_load((GYOKER / "compose.eles.yaml").read_text(encoding="utf-8"))


@pytest.mark.db_nelkul
def test_req308_eles_compose_szolgaltatasok(eles_compose):
    """REQ-308: minden összetevő benne van, leállás után újraindul; kívülről csak a Caddy érhető el (80, 443);
    az adatbázisnak nincs kifelé nyitott portja; az alkalmazás éles módban, OIDC-vel indul."""
    sz = eles_compose["services"]
    assert {"db", "api", "munkas", "web", "caddy", "mentes"} <= set(sz)
    assert all(s.get("restart") == "unless-stopped" for s in sz.values())
    nyitott = {nev for nev, s in sz.items() if s.get("ports")}
    assert nyitott == {"caddy"} and sz["caddy"]["ports"] == ["80:80", "443:443"]
    assert sz["api"]["environment"]["ENV"] == "eles" and sz["api"]["environment"]["AUTH_MODE"] == "oidc"
    assert sz["munkas"]["command"] == ["python", "-m", "app.munkas"]


@pytest.mark.db_nelkul
def test_req308_titok_nincs_a_leirasban(eles_compose):
    """REQ-308, NFR-07: a titkok csak változóként szerepelnek, kötelező értékkel (${…:?})."""
    kornyezet = eles_compose["services"]["api"]["environment"]
    for kulcs in ("SECRET_KEY", "OIDC_TITOK"):
        assert kornyezet[kulcs].startswith("${") and ":?" in kornyezet[kulcs]
    assert ":?" in kornyezet["DATABASE_URL"]


@pytest.mark.db_nelkul
def test_req309_napi_mentes_torles_nelkul(eles_compose):
    """REQ-309, K-17: naponta egy dátumozott logikai mentés; a mentés szolgáltatás nem töröl fájlt."""
    parancs = "\n".join(eles_compose["services"]["mentes"]["command"])
    assert "pg_dump" in parancs and "-Fc" in parancs and "date -u" in parancs and "sleep 86400" in parancs
    assert not re.search(r"\brm\b|find .*-delete", parancs)
