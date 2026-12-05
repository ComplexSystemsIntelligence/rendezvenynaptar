"""Közös tesztkörnyezet: valódi PostgreSQL (rendezveny_teszt), séma Alembic-kel, tesztenként üres táblák."""

import os

os.environ.setdefault("ENV", "teszt")
os.environ.setdefault("AUTH_MODE", "fejlesztoi")
os.environ.setdefault(
    "DATABASE_URL", "postgresql+psycopg://rendezveny:fejlesztoi-jelszo@localhost:5432/rendezveny_teszt"
)

import pytest  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app import db  # noqa: E402
from app.modellek import Alap, Campus, Egyseg, Felhasznalo, Szerep, Szerepkor, Tema  # noqa: E402

API = os.path.dirname(os.path.dirname(__file__))
TORZSADAT = {"tema", "campus"}


def alembic_config() -> Config:
    c = Config(os.path.join(API, "alembic.ini"))
    c.set_main_option("script_location", os.path.join(API, "alembic"))
    return c


@pytest.fixture(scope="session")
def sema():
    command.downgrade(alembic_config(), "base")
    command.upgrade(alembic_config(), "head")
    yield


@pytest.fixture(autouse=True)
def ures_tablak(request):
    """Tesztenként üres táblák. A `db_nelkul` jelölésű tesztek adatbázis nélkül futnak (egységtesztek,
    tulajdonságalapú tesztek, mutációs tesztelés: `pytest -m db_nelkul`)."""
    if request.node.get_closest_marker("db_nelkul"):
        yield
        return
    request.getfixturevalue("sema")
    # A témák és campusok törzsadatai a 0006-os migrációból jönnek (REQ-206), ezeket nem ürítjük.
    tablak = ", ".join(t.name for t in Alap.metadata.sorted_tables if t.name not in TORZSADAT)
    with db.motor().begin() as k:
        k.execute(text(f"TRUNCATE {tablak} RESTART IDENTITY CASCADE"))
    yield


@pytest.fixture
def s():
    with Session(db.motor(), expire_on_commit=False) as munkamenet:
        yield munkamenet


@pytest.fixture
def app():
    from app.main import app as alkalmazas

    return alkalmazas


@pytest.fixture
def kliens(app):
    return TestClient(app)


class Szereplok:
    """Két kar, három egység, a migráció témái és campusai, valamint tesztfelhasználók.

    Közös karbantartás (ADR-0006): a szerkesztéshez nem kell szerepkör; a szerepkörök csak az
    egységhez tartozást (egységen belüli láthatóság) és az értesítések címzettjeit jelölik.
    """

    def __init__(self, s: Session, app):
        self.s, self.app = s, app
        self.ttk = Egyseg(nev="Informatikai Intézet", kar="Műszaki Informatikai Kar")
        self.mik2 = Egyseg(nev="Villamosmérnöki Intézet", kar="Műszaki Informatikai Kar")
        self.gtk = Egyseg(nev="Gazdaságtudományi Kar Dékáni Hivatal", kar="Gazdaságtudományi Kar")
        s.add_all([self.ttk, self.mik2, self.gtk])
        s.flush()
        self.tema = {t.nev: t for t in s.query(Tema)}
        self.campus = {c.nev: c for c in s.query(Campus)}
        self.szervezo = self._f("Szervező Szilvia", "szervezo@teszt.hu", (Szerep.szervezo, self.ttk))
        self.kommunikacio = self._f("Kommunikációs Kata", "komm@teszt.hu", (Szerep.kommunikacio, self.gtk))
        self.egysegazda = self._f("Egységgazda Ede", "gazda@teszt.hu", (Szerep.egysegazda, self.ttk))
        self.munkatars = self._f("Munkatárs Mária", "munkatars@teszt.hu")
        self.gtk_szervezo = self._f("GTK Gábor", "gtk@teszt.hu", (Szerep.szervezo, self.gtk))
        s.commit()

    def _f(self, nev, email, *szerepek):
        f = Felhasznalo(nev=nev, email=email)
        self.s.add(f)
        self.s.flush()
        for szerep, egyseg in szerepek:
            self.s.add(Szerepkor(felhasznalo_id=f.id, egyseg_id=egyseg.id, szerep=szerep))
        return f

    def kliens(self, f: Felhasznalo | None) -> TestClient:
        """Új kliens az adott felhasználó munkamenetével (None: bejelentkezés nélküli látogató)."""
        k = TestClient(self.app)
        if f is not None:
            r = k.get("/api/fejlesztoi/bejelentkezes", params={"email": f.email})
            assert r.status_code == 200, r.text
        return k


@pytest.fixture
def sz(s, app) -> Szereplok:
    return Szereplok(s, app)


def adatok(egyseg_id: int, **felulir) -> dict:
    """Érvényes rendezvényadatok; a tesztek csak az eltérést adják meg."""
    alap = {
        "cim": "Nyílt nap",
        "kezdes": "2027-05-10T10:00:00+02:00",
        "befejezes": "2027-05-10T14:00:00+02:00",
        "helyszin": "Egyetem u. 10., B épület",
        "egyseg_id": egyseg_id,
        "tema_idk": [4],  # Tudomány (a 0006-os migráció sorrendje szerint)
        "campus_idk": [1],  # Veszprém
        "lathatosag": "nyilvanos",
        "felelosok": [{"nev": "Szervező Szilvia", "email": "szervezo@teszt.hu"}],
    }
    alap.update(felulir)
    return alap


@pytest.fixture
def ertesito(app):
    from app.ertesites import MemoriaErtesito
    from app.ertesites import ertesito as fuggoseg

    m = MemoriaErtesito()
    app.dependency_overrides[fuggoseg] = lambda: m
    yield m
    app.dependency_overrides.pop(fuggoseg, None)


@pytest.fixture
def rendezveny(sz):
    """Gyár: létrehoz egy rendezvényt a TTK szervezőjével, és a kívánt állapotba viszi."""

    def gyar(allapot: str = "piszkozat", ki: Felhasznalo | None = None, **felulir) -> int:
        k = sz.kliens(ki or sz.szervezo)
        r = k.post("/api/rendezvenyek", json=adatok(sz.ttk.id, **felulir))
        assert r.status_code == 201, r.text
        rid = r.json()["id"]
        for muvelet in {"piszkozat": [], "kozzetett": ["kozzetetel"], "lemondott": ["lemondas"]}[allapot]:
            v = k.post(f"/api/rendezvenyek/{rid}/{muvelet}")
            assert v.status_code == 200, v.text
        return rid

    return gyar


@pytest.fixture
def tar(app, tmp_path):
    """A háttérdokumentumok ideiglenes könyvtárba kerülnek (REQ-207)."""
    from app.modulok.dokumentumok.tar import KonyvtarTar
    from app.modulok.dokumentumok.tar import tar as fuggoseg

    t = KonyvtarTar(tmp_path)
    app.dependency_overrides[fuggoseg] = lambda: t
    yield t
    app.dependency_overrides.pop(fuggoseg, None)


@pytest.fixture
def uj_app(monkeypatch):
    """Új alkalmazáspéldány tetszőleges környezeti beállításokkal (a beállítás-gyorsítótár ürítésével)."""
    from app import config, main

    def gyar(**env):
        for k, v in env.items():
            monkeypatch.setenv(k, v)
        config.beallitasok.cache_clear()
        return main.letrehoz()

    yield gyar
    monkeypatch.undo()
    config.beallitasok.cache_clear()


OIDC_ENV = {
    "AUTH_MODE": "oidc",
    "OIDC_KIADO": "https://sso.pelda.hu/realms/egyetem",
    "OIDC_KLIENS": "rendezvenynaptar",
    "OIDC_TITOK": "teszt-titok",
}
