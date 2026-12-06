# PR: A SPEC 001 backendje (TASKS 1–18)

**Ág:** `feature/001-backend` (a mintaprojektben: `modul-08`) · **Kockázati osztály:** R2 · **Átnéző:** két fő (J4)

## Mit és miért
A jóváhagyott PLAN 001 szerinti moduláris monolit backend: rögzítés, jóváhagyási munkafolyamat, igények,
nyilvános API. A szerződés (openapi.yaml) 0.2.0-ra változott: a szerepkör visszavonása (REQ-051) kimaradt
belőle – ezt a megvalósítás közben vettük észre; a szerződés módosítása külön jóváhagyást kapott.

## Döntések a megvalósítás közben
- Üres opcionális szövegmező a válaszból kimarad (nem `null`): a szerződésteszt mutatta, hogy a
  szerződés `string` típust ír elő.
- REQ-028 a K-05 döntéséig: jóváhagyott rendezvény csak megjegyzésben módosítható (409).
- Ismeretlen e-mail-címre kiosztott szerepkör előzetesen felveszi a felhasználót (első SSO-belépéskor kötődik).
- A nyilvános lekérdezés a kapcsolódó adatot be sem tölti (`raiseload`), így a felelősök adata
  szerkezetileg sem kerülhet ki (NFR-03).

## Ellenőrzés
- `make ellenorzes`: ruff, 130 teszt valódi PostgreSQL-en, szerződésteszt, migrációk le- és felfelé
- Kézi: `make mintaadatok api`, majd a /docs felületen a fő forgatókönyv

## Követelmény–teszt táblázat (`make lefedettseg`)
| Követelmény | Prioritás | Állapot | Tesztfájlok | Megjegyzés |
|---|---|---|---|---|
| REQ-001 | M | lefedve | test_rendezveny_letrehozas.py |  |
| REQ-002 | M | lefedve | test_rendezveny_letrehozas.py |  |
| REQ-003 | M | lefedve | test_idopontok.py |  |
| REQ-004 | M | lefedve | test_idopontok.py, test_nyilvanos.py |  |
| REQ-005 | S | lefedve | test_utkozes.py |  |
| REQ-010 | M | lefedve | test_igenyek.py |  |
| REQ-011 | M | lefedve | test_mediaigenyek.py |  |
| REQ-020 | M | lefedve | test_allapotgep.py, test_bekuldes.py |  |
| REQ-021 | M | részleges | test_bekuldes.py | értesítés interfészen át tesztelve; valódi e-mail-küldés a 11. modulban |
| REQ-022 | M | lefedve | test_allapotgep.py, test_bekuldes.py, test_modositas.py |  |
| REQ-023 | M | lefedve | test_allapotgep.py, test_jovahagyas.py |  |
| REQ-024 | M | lefedve | test_allapotgep.py, test_jovahagyas.py |  |
| REQ-025 | M | lefedve | test_jovahagyas.py |  |
| REQ-026 | S | kivétel |  | emlékeztető háttérfeladattal – 11. modul |
| REQ-027 | M | lefedve | test_allapotgep.py, test_lemondas.py, test_mediaigenyek.py, test_nyilvanos.py |  |
| REQ-028 | S | részleges | test_modositas.py | a K-05 döntésére vár; addig a jóváhagyott rendezvény csak megjegyzésben módosítható |
| REQ-030 | M | lefedve | test_mediaigenyek.py |  |
| REQ-031 | M | lefedve | test_mediaigenyek.py |  |
| REQ-040 | M | lefedve | test_nyilvanos.py |  |
| REQ-041 | M | lefedve | test_nyilvanos.py |  |
| REQ-042 | M | lefedve | test_lathatosag.py, test_nyilvanos.py |  |
| REQ-043 | M | részleges | test_nyilvanos.py | az egységszűrés API-része tesztelve; a lista- és havi nézet a 10. modulban |
| REQ-050 | M | részleges | test_azonositas.py, test_migracio.py | fejlesztői azonosítás tesztelve; az OpenID Connect-folyamat a 11. modulban |
| REQ-051 | M | lefedve | test_migracio.py, test_szerepkorok.py |  |

## MI-közreműködés
A kódot és a teszteket Claude Code írta a TASKS.md lépései szerint, lépésenként futtatott tesztekkel;
a szerződésmódosítást és a fenti döntéseket ember hagyta jóvá.
