# Rendezvénynaptár – backend (api/)

FastAPI + SQLAlchemy 2 + Alembic + PostgreSQL. A szerződés: [`docs/api/openapi.yaml`](../docs/api/openapi.yaml)
(ADR-0004); a terv: [`specs/001-rendezvenyek/PLAN.md`](../specs/001-rendezvenyek/PLAN.md).

## Indítás

```bash
cp .env.example .env          # a tároló gyökerében
make db                       # PostgreSQL 17 (Docker Compose), benne a rendezveny_teszt adatbázis is
make api-telepites            # uv sync
make migracio mintaadatok     # séma + tesztfelhasználók
make api                      # http://localhost:8000/docs
```

Fejlesztői bejelentkezés (csak `AUTH_MODE=fejlesztoi`, élesben nem indul):
`http://localhost:8000/api/fejlesztoi/bejelentkezes?email=szervezo@pelda.hu` – további tesztfelhasználók:
`munkatars@` (szerepkör nélkül), `komm@`, `gazda@`, `gtk@pelda.hu`. Közös karbantartás (ADR-0006): bármely
bejelentkezett munkatárs felvehet, szerkeszthet, közzétehet és lemondhat rendezvényt, és feltölthet háttérdokumentumot.

## Szerkezet

```
app/
  main.py          az alkalmazás összeállítása (routerek, hibakezelés)
  config.py        beállítások; AUTH_MODE=fejlesztoi élesben tilos (ADR-0003)
  db.py            SQLAlchemy-motor, kérésenkénti munkamenet (DB függőség)
  hibak.py         RFC 9457 Problem Details, magyar mezőhibák
  azonositas.py    munkamenet-süti, fejlesztői bejelentkezés
  ertesites.py     Ertesito interfész (naplózó / memóriabeli; e-mail a 10. modulban)
  modulok/
    jogosultsag/   egységek, felhasználók, szerepkörök (REQ-050, REQ-051)
    rendezvenyek/  rögzítés, láthatóság, módosítás, témák, campusok, ütközés (REQ-001…005, REQ-042, REQ-201…205)
    munkafolyamat/ állapotgép (allapotgep.py): közzététel, visszavonás, lemondás; napló (REQ-027, REQ-203, NFR-05)
    igenyek/       szervezési és médiaigények (REQ-010, REQ-011, REQ-031, REQ-208)
    dokumentumok/  háttérdokumentumok, fájltár (tar.py) (REQ-207)
    kozzetetel/    nyilvános API és iCal személyes adat nélkül (REQ-040…043, REQ-101…103, REQ-206, NFR-03)
  munkanap.py      munkanapok (Mt. 102. §, évenkénti munkarend; REQ-209, K-12)
alembic/versions/  0001…0006 – mindegyik visszafordítható (a 0006 adatmigrációval: ADR-0006)
tests/             teszt valódi PostgreSQL-en; szerzodes.py: válaszok mérése a szerződéshez
scripts/lefedettseg.py   követelmény–teszt táblázat
```

## Integrációk (10. modul)

- **Háttérfolyamat:** `make munkas` – a kimenő értesítések küldése (ADR-0005). Helyben a levelek a Mailpitben:
  http://localhost:8025. A REQ-026 emlékeztető jóváhagyás híján szünetel; új tárgyát a K-11 dönti el
  (a munkanapok számítása már kész: `app/munkanap.py`, K-03b).
- **iCal:** `GET /api/public/events.ics?egyseg=…&tema=…&campus=…` (RFC 5545; a `tema` és a `campus` ismételhető,
  bármelyik egyezése elég); listák: `GET /api/public/temak`, `GET /api/public/campusok`.
- **Beágyazás (K-08):** bárhonnan (`CORS_EREDETEK=*`, csak GET, süti nélkül); `<rn-naptar egyseg="…" tema="3,5" campus="1">`.
- **Háttérdokumentumok:** `DOKUMENTUM_TAR` könyvtárba kerülnek (véletlen kulccsal); élesben objektumtár (15. modul).
- **Sebességkorlát:** a nyilvános API kliensenként percenként `NYILVANOS_KORLAT_PERC` kérést enged (429 + Retry-After).
- **Egyetemi bejelentkezés:** `AUTH_MODE=oidc` és `OIDC_KIADO`, `OIDC_KLIENS`, `OIDC_TITOK`; útvonalak: `/api/auth/…`.
- **MCP-szerver:** `app/mcp_szerver.py` – három csak olvasó eszköz (keresés egységre, témára és campusra, részletek,
  téma- és campuslista);
  helyben a Claude Code a `.mcp.json`-ból indítja, távolról (K-09) a `POST /mcp` végponton érhető el
  (Streamable HTTP, hitelesítés nélkül, sebességkorláttal): `claude mcp add --transport http rendezvenynaptar https://…/mcp`.

## Ellenőrzés

`make ellenorzes` (ruff + pytest) · `make lefedettseg` (a PR leírásába)
