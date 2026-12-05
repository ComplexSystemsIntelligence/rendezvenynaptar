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
`jovahagyo@`, `komm@`, `gazda@`, `gtk@pelda.hu`.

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
    rendezvenyek/  rögzítés, láthatóság, módosítás, ütközés (REQ-001…005, REQ-022, REQ-042)
    jovahagyas/    állapotgép (allapotgep.py), napló (REQ-020…027, NFR-05)
    igenyek/       szervezési és médiaigények (REQ-010, REQ-011, REQ-030, REQ-031)
    kozzetetel/    nyilvános API személyes adat nélkül (REQ-040…043, NFR-03)
alembic/versions/  0001…0003 – mindegyik visszafordítható
tests/             130 teszt valódi PostgreSQL-en; szerzodes.py: válaszok mérése a szerződéshez
scripts/lefedettseg.py   követelmény–teszt táblázat
```

## Integrációk (10. modul)

- **Háttérfolyamat:** `make munkas` – a kimenő értesítések küldése (ADR-0005) és a REQ-026 emlékeztető
  (`EMLEKEZTETO_MUNKANAP`, K-03: 3 munkanap; 0 kikapcsolja). Helyben a levelek a Mailpitben: http://localhost:8025.
- **iCal:** `GET /api/public/events.ics?egyseg=…&tipus=…` (RFC 5545); típuslista: `GET /api/public/tipusok`.
- **Beágyazás (K-08):** bárhonnan (`CORS_EREDETEK=*`, csak GET, süti nélkül); `<rn-naptar egyseg="…" tipus="…">`.
- **Sebességkorlát:** a nyilvános API kliensenként percenként `NYILVANOS_KORLAT_PERC` kérést enged (429 + Retry-After).
- **Egyetemi bejelentkezés:** `AUTH_MODE=oidc` és `OIDC_KIADO`, `OIDC_KLIENS`, `OIDC_TITOK`; útvonalak: `/api/auth/…`.
- **MCP-szerver:** `app/mcp_szerver.py` – három csak olvasó eszköz (keresés egységre és típusra, részletek, típuslista);
  helyben a Claude Code a `.mcp.json`-ból indítja, távolról (K-09) a `POST /mcp` végponton érhető el
  (Streamable HTTP, hitelesítés nélkül, sebességkorláttal): `claude mcp add --transport http rendezvenynaptar https://…/mcp`.

## Ellenőrzés

`make ellenorzes` (ruff + pytest) · `make lefedettseg` (a PR leírásába)
