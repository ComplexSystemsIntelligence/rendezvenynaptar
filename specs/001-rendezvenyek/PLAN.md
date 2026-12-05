# PLAN 001: Rendezvények rögzítése, jóváhagyása és közzététele
Állapot: **mintamegoldás – jóváhagyva (J2)** · Jóváhagyta: dr. Abonyi János, 2026-12-05
Kapcsolódó: [SPEC.md](SPEC.md) · [architektúra](../../docs/architektura.md) · ADR-0001…0004

## Megközelítés
Moduláris monolit FastAPI-val (ADR-0001), PostgreSQL + SQLAlchemy 2 + Alembic (ADR-0002). Az API a
`docs/api/openapi.yaml` szerződést valósítja meg (ADR-0004); a szerződésteszt a generált sémát vele veti
össze. A jóváhagyási folyamat egy kis, tiszta állapotgép a `jovahagyas` modulban (megengedett átmenetek
táblázata), minden átmenet tranzakcióban, naplóbejegyzéssel. Az értesítés kezdetben szinkron, egy
cserélhető `Ertesito` interfész mögött (teszteknél memóriabeli); a háttérfeladatos változat a 10. modulban.

Elvetett alternatívák: állapotgép-könyvtár (kevés átmenethez fölösleges függőség); adatbázis-triggeres
napló (nehezebben tesztelhető, a felhasználó azonosítása körülményes).

Technikai alapértékek (a vezető fejlesztő döntése, nem üzleti szabály): a nyilvános lista alapértelmezett
időablaka a mai naptól 92 nap; oldalanként legfeljebb 500 elem.

## Érintett fájlok és interfészek
- `api/app/main.py`, `api/app/config.py`, `api/app/db.py`
- `api/app/modulok/{rendezvenyek,igenyek,jovahagyas,kozzetetel,jogosultsag}/` – `routes.py`, `service.py`, `models.py`, `schemas.py`
- `api/alembic/` – migrációk
- `api/tests/` – egység-, integrációs és szerződéstesztek
- Interfész: `docs/api/openapi.yaml`

## Lépések (mindegyik ≤ ~1 óra, önállóan tesztelhető) – részletesen: TASKS.md

## Tesztstratégia
- Egységtesztek: állapotgép (minden megengedett és tiltott átmenet), validáció, ütközésfigyelés.
- Integrációs tesztek: valódi PostgreSQL konténerben, HTTP-szinten (httpx TestClient), szerepkörönként.
- Szerződésteszt: a FastAPI által generált séma útvonalai, metódusai és állapotkódjai megegyeznek az openapi.yaml-lel.
- Minden teszt neve vagy dokumentációja REQ-azonosítót tartalmaz; a PR-ban követelmény–teszt táblázat.

## Kockázatok és visszaállítás
- **Jogosultsági hiba (R2):** minden módosító végpontra szerepkör × egység tesztmátrix; biztonsági átnézés (13. modul).
- **Fejlesztői azonosítási mód élesben (ADR-0003):** induláskor tiltás, ha `ENV=eles`; teszt rá.
- **Időzóna (REQ-004):** `timestamptz`, ISO 8601 időzónával; teszt az időszámítás-váltás napjára (AC-004a).
- **Migráció:** minden migráció visszafordítható (`alembic downgrade -1` a CI-ben is lefut).
- Visszaállítás: a funkció egyetlen ágon fejlődik; összefésülés csak zöld CI és két átnézés után.
