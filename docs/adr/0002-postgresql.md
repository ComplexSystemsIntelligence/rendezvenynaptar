# ADR-0002: PostgreSQL relációs adatbázis
Dátum: 2026-12-05 · Állapot: elfogadott

## Kontextus
Az adatok erősen kapcsolódnak (rendezvény – egység – felelős – igény – jóváhagyás), a jóváhagyási
állapotváltásoknak tranzakciósan kell lezajlaniuk (REQ-020…027), az időpontokat időzónával kell kezelni
(REQ-004), és minden állapotváltozás naplózandó (NFR-05).

## Döntés
PostgreSQL 17, SQLAlchemy 2 ORM-mel és Alembic-migrációkkal. Az időpontok `timestamptz` típusúak (UTC-ben
tárolva). Helyi fejlesztéshez Docker Compose, felhőben felügyelt PostgreSQL (15. modul).

## Megfontolt alternatívák
- **SQLite**: egyszerű, fájlalapú – de az egyidejű írás és a felhős üzemeltetés korlátozott; a tesztekben
  is más viselkedést mutatna, mint élesben.
- **Dokumentumadatbázis (MongoDB)**: rugalmas séma – de a kapcsolatok és a tranzakciós állapotváltások
  természetesebben fejezhetők ki relációs modellben.

## Következmények
- A tesztek valódi PostgreSQL-en futnak (konténerben), nem helyettesítő adatbázison.
- Minden sémaváltozás visszafordítható Alembic-migráció (R2-es kockázat: átnézés kötelező).

## MI-közreműködés
A tervezetet Claude Code készítette; átnézte és jóváhagyta: dr. Abonyi János.
