# TASKS 001

## Alapok
- [x] 1. Projektváz: FastAPI-alkalmazás, beállítások, `GET /api/health`, pytest + ruff (–) — teszt: tests/test_health.py
- [x] 2. Adatbázis-kapcsolat, Alembic, első migráció: egység, felhasználó, szerepkör (REQ-050, REQ-051) — teszt: tests/test_migracio.py
- [x] 3. Fejlesztői azonosítás (`AUTH_MODE=fejlesztoi`) és `GET /api/me`; élesben tiltva (ADR-0003, NFR-04) — teszt: tests/test_azonositas.py

## Rendezvények
- [x] 4. Rendezvény és felelős modell, migráció; `POST /api/rendezvenyek` kötelező mezőkkel (REQ-001, REQ-002) — teszt: tests/test_rendezveny_letrehozas.py
- [x] 5. Időpontok érvényessége és időzóna (REQ-003, REQ-004) — teszt: tests/test_idopontok.py
- [x] 6. Lista és részletek láthatóság szerint (REQ-042) — teszt: tests/test_lathatosag.py
- [x] 7. Ütközésfigyelés kiemelt rendezvényekre (REQ-005) — teszt: tests/test_utkozes.py

## Jóváhagyás
- [x] 8. Állapotgép: megengedett átmenetek táblázata, naplóbejegyzés (REQ-020, REQ-022…024, REQ-027, NFR-05) — teszt: tests/test_allapotgep.py
- [x] 9. Beküldés, visszavonás és értesítés interfész (REQ-020, REQ-021, REQ-022) — teszt: tests/test_bekuldes.py
- [x] 10. Jóváhagyás és visszaküldés jogosultsággal (REQ-023, REQ-024, REQ-025) — teszt: tests/test_jovahagyas.py
- [x] 11. Módosítás állapottól függően (REQ-022) — teszt: tests/test_modositas.py
- [x] 12. Lemondás (REQ-027) — teszt: tests/test_lemondas.py

## Igények és közzététel
- [x] 13. Szervezési igények (REQ-010) — teszt: tests/test_igenyek.py
- [x] 14. Médiaigények és kommunikációs feladatlista (REQ-011, REQ-030, REQ-031) — teszt: tests/test_mediaigenyek.py
- [x] 15. Nyilvános lista személyes adat nélkül, szűrés egységre (REQ-040, REQ-041, REQ-043, NFR-03) — teszt: tests/test_nyilvanos.py
- [x] 16. Szerepkör-kiosztás (REQ-051) — teszt: tests/test_szerepkorok.py

## Ellenőrzés
- [x] 17. Szerződésteszt az openapi.yaml ellen (ADR-0004) — teszt: tests/test_szerzodes.py
- [x] 18. Követelmény–teszt lefedettségi jelentés (szkript: REQ-azonosítók a tesztekben vs. SPEC) — teszt: tests/test_lefedettseg.py

Megjegyzés a 16. lépéshez: a szerződésből hiányzott a szerepkör visszavonása (REQ-051) – a szerződés 0.2.0
változata pótolja (DELETE /api/egysegek/{egysegId}/szerepkorok/{szerepkorId}).

(Az emlékeztető, REQ-026, a 10. modul háttérfeladataival készül; a REQ-028 a K-05 döntésére vár.)
