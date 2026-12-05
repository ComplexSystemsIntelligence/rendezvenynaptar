"""1. lépés: projektváz."""


def test_health_valaszol(kliens):
    r = kliens.get("/api/health")
    assert r.status_code == 200
    assert r.json()["allapot"] == "rendben"


def test_ismeretlen_utvonal_rfc9457(kliens):
    r = kliens.get("/api/nincs-ilyen")
    assert r.status_code == 404
    assert r.headers["content-type"].startswith("application/problem+json")
    assert r.json()["status"] == 404
