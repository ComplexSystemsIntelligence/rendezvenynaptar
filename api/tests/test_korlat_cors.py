"""NFR-04 sebességkorlát és SPEC 002 REQ-111 (CORS a beágyazott naptárhoz)."""

from fastapi.testclient import TestClient

from app.korlat import Vodor


def test_vodor_kapacitas_es_toltodes():
    v = Vodor(perc=2)
    assert v.enged("a", 0) == 0 and v.enged("a", 0) == 0
    assert v.enged("a", 0) > 0, "a harmadik azonnali kérés már vár"
    assert v.enged("b", 0) == 0, "kliensenként külön vödör"
    assert v.enged("a", 30) == 0, "fél perc alatt egy token visszatöltődik"


def test_nfr04_429_retry_afterrel(uj_app, sz):
    k = TestClient(uj_app(NYILVANOS_KORLAT_PERC="2"))
    assert [k.get("/api/public/events").status_code for _ in range(3)] == [200, 200, 429]
    r = k.get("/api/public/events")
    assert r.headers["content-type"].startswith("application/problem+json")
    assert int(r.headers["retry-after"]) >= 1
    assert k.get("/api/egysegek").status_code == 401, "a korlát csak a nyilvános API-ra vonatkozik"


def test_ac111a_cors_csak_engedelyezett_eredetnek(uj_app, sz):
    k = TestClient(uj_app(CORS_EREDETEK="https://mik.uni-pannon.hu"))
    jo = k.get("/api/public/events", headers={"Origin": "https://mik.uni-pannon.hu"})
    assert jo.headers.get("access-control-allow-origin") == "https://mik.uni-pannon.hu"
    rossz = k.get("/api/public/events", headers={"Origin": "https://tamado.pelda"})
    assert "access-control-allow-origin" not in rossz.headers
    elozetes = k.options(
        "/api/rendezvenyek",
        headers={"Origin": "https://mik.uni-pannon.hu", "Access-Control-Request-Method": "POST"},
    )
    assert "POST" not in elozetes.headers.get("access-control-allow-methods", "")
