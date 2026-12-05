"""17. lépés: szerződésteszt az openapi.yaml ellen (ADR-0004).

Három szinten: (1) ugyanazok az útvonalak és metódusok, (2) ugyanaz a sikeres állapotkód,
(3) egy teljes munkafolyamat minden válasza – a hibák is – megfelel a szerződés sémáinak."""

import pytest

from tests.conftest import adatok
from tests.szerzodes import ellenoriz, szerzodes

METODUSOK = {"get", "post", "patch", "put", "delete"}


def _muveletek(paths: dict) -> set[tuple[str, str]]:
    return {(p, m) for p, v in paths.items() for m in v if m in METODUSOK}


@pytest.fixture
def teljes_app(uj_app):
    """Az OIDC-végpontok csak oidc módban regisztrálódnak, ezért a szerződést ebben a módban vetjük össze."""
    from tests.conftest import OIDC_ENV

    return uj_app(**OIDC_ENV)


def test_utvonalak_es_metodusok_egyeznek(teljes_app):
    generalt = _muveletek(teljes_app.openapi()["paths"])
    szerzodott = _muveletek(szerzodes()["paths"])
    assert generalt - szerzodott == set(), "a kód olyat is kínál, ami nincs a szerződésben"
    assert szerzodott - generalt == set(), "a szerződés olyat ígér, ami nincs megvalósítva"


def test_operation_id_es_sikeres_kod_egyezik(teljes_app):
    generalt = teljes_app.openapi()["paths"]
    for p, m in _muveletek(szerzodes()["paths"]):
        sz, g = szerzodes()["paths"][p][m], generalt[p][m]
        assert g["operationId"] == sz["operationId"], (p, m)
        siker_sz = {k for k in sz["responses"] if k.startswith("2")}
        siker_g = {k for k in g["responses"] if k.startswith("2")}
        assert siker_g == siker_sz, (p, m, siker_g, siker_sz)


@pytest.fixture
def ellenorzo(sz):
    """Kliensgyár, amely minden választ a szerződéshez mér."""

    def kliens(f):
        k = sz.kliens(f)
        k.event_hooks = {"response": []}
        eredeti = k.request

        def kerdes(*a, **kw):
            v = eredeti(*a, **kw)
            ellenoriz(v)
            return v

        k.request = kerdes
        return k

    return kliens


def test_teljes_munkafolyamat_a_szerzodes_szerint(sz, ellenorzo, tar):
    szervezo, munkatars, komm = ellenorzo(sz.szervezo), ellenorzo(sz.munkatars), ellenorzo(sz.kommunikacio)
    latogato, gazda = ellenorzo(None), ellenorzo(sz.egysegazda)

    assert latogato.get("/api/me").status_code == 401
    szervezo.get("/api/me")
    szervezo.get("/api/egysegek")
    latogato.get("/api/public/temak")
    latogato.get("/api/public/campusok")
    assert szervezo.post("/api/rendezvenyek", json=adatok(sz.ttk.id, felelosok=[])).status_code == 422
    rid = szervezo.post("/api/rendezvenyek", json=adatok(sz.ttk.id, kiemelt=True)).json()["id"]
    munkatars.patch(
        f"/api/rendezvenyek/{rid}", json={"leiras": "Bemutatkoznak a laborok.", "campus_idk": [1, 2]}
    )
    munkatars.post(
        f"/api/rendezvenyek/{rid}/igenyek",
        json={"tipus": "helyszin", "leiras": "Aula", "felelos_nev": "Gondnok Géza", "hatarido": "2027-05-01"},
    )
    munkatars.post(f"/api/rendezvenyek/{rid}/mediaigenyek", json={"tipus": "foto", "hatarido": "2027-05-08"})
    did = munkatars.post(
        f"/api/rendezvenyek/{rid}/dokumentumok",
        files={"fajl": ("program.pdf", b"%PDF-1.7\nprogram", "application/pdf")},
    ).json()["id"]
    assert (
        munkatars.post(
            f"/api/rendezvenyek/{rid}/dokumentumok",
            files={"fajl": ("x.exe", b"MZ", "application/octet-stream")},
        ).status_code
        == 422
    )
    munkatars.get(f"/api/dokumentumok/{did}")
    assert latogato.get(f"/api/dokumentumok/{did}").status_code == 401
    assert munkatars.post(f"/api/rendezvenyek/{rid}/visszavonas").status_code == 409
    munkatars.post(f"/api/rendezvenyek/{rid}/kozzetetel")
    szervezo.patch(f"/api/rendezvenyek/{rid}", json={"helyszin": "Aula"})
    szervezo.post(f"/api/rendezvenyek/{rid}/visszavonas")
    szervezo.post(f"/api/rendezvenyek/{rid}/kozzetetel")
    munkatars.get(f"/api/rendezvenyek/{rid}/naplo")
    munkatars.get("/api/rendezvenyek", params={"allapot": "kozzetett"})
    munkatars.get(f"/api/rendezvenyek/{rid}")
    latogato.get("/api/public/events", params={"tol": "2027-01-01T00:00:00+01:00", "tema": [4, 5]})
    latogato.get("/api/public/events.ics", params={"campus": 1})
    [m] = komm.get("/api/mediaigenyek").json()
    komm.post(f"/api/mediaigenyek/{m['id']}/befogadas")
    komm.post(f"/api/mediaigenyek/{m['id']}/lezaras")
    assert komm.post(f"/api/mediaigenyek/{m['id']}/lezaras").status_code == 409
    szid = gazda.post(
        f"/api/egysegek/{sz.ttk.id}/szerepkorok",
        json={"felhasznalo_email": "uj@teszt.hu", "szerep": "szervezo"},
    ).json()["id"]
    gazda.delete(f"/api/egysegek/{sz.ttk.id}/szerepkorok/{szid}")
    munkatars.delete(f"/api/dokumentumok/{did}")
    munkatars.post(f"/api/rendezvenyek/{rid}/lemondas")
    assert szervezo.get("/api/rendezvenyek/9999").status_code == 404
