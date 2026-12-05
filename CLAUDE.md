# Rendezvénynaptár
Egyetemi rendezvénynaptár, a „Vibe coding és hatékony szoftverfejlesztés MI-ágensekkel” tankönyv mintaprojektje.
Projektleírás: @docs/mintaprojekt.md · Alapelvek: @docs/alapelvek.md

## Környezet
- Fejlesztői konténer: .devcontainer/ (Python 3.12, Node.js 22, gh, Claude Code) – VS Code: „Reopen in Container”
- Adatbázis: `docker compose up -d` (PostgreSQL 17, localhost:5432); kapcsolat: .env.example alapján .env
- Szerkezet: api/ (FastAPI, 8. modul), web/ (React + TypeScript + Vite, 9. modul); tervezett: mobile/ (Expo)

## Parancsok (Makefile)
- `make db` · `make migracio` · `make api` (http://localhost:8000/docs)
- `make test-api` – pytest a rendezveny_teszt adatbázison; `make lint-api` – ruff
- `make munkas` – értesítések és emlékeztetők; levelek: http://localhost:8025 (Mailpit)
- `make web` (http://localhost:5173) · `make test-web` · `make lint-web`
- PR előtt: `make ellenorzes` (lint + teszt, backend és felület)

## Backend-szabályok (api/)
- Moduláris monolit: app/modulok/<modul>/{models,schemas,service,routes}.py; az útvonalban nincs üzleti logika
- A szerződés a docs/api/openapi.yaml (ADR-0004): eltérni csak a szerződés módosításával és J2-jóváhagyással szabad
- Hibák RFC 9457 formában (app/hibak.py: Problema); 409 a tiltott állapotátmenetre
- Jogosultság a szolgáltatásrétegben, szerepkör × egység szerint (NFR-04); minden új végponthoz 401/403-teszt
- Sémaváltozás csak Alembic-migrációval; a downgrade is működjön (test_migracio.py)
- Minden teszt neve vagy docstringje hivatkozik a REQ-azonosítóra

## Munkarend
- Új funkció előtt: specs/<azonosító>-<név>/SPEC.md (/fejlesztoi-keszlet:spec-interview), jóváhagyás után PLAN.md
- Sablonok: docs/templates/ – SPEC, PLAN, TASKS, ADR, PR
- Ág: feature/<azonosító>-<rövid-név>; a main ágra közvetlenül soha
- Commit: Conventional Commits, REQ-hivatkozással, pl. `docs(spec): …`, `feat(REQ-010): …`

## Szabályok a specifikációhoz
- Üzleti szabályt (szám, határidő, jogosultság, kivétel) nem találunk ki: ami nem a termékgazdától jön, az nyitott kérdés
- A specifikáció jóváhagyott állapotát csak ember állíthatja be

## Felület-szabályok (web/)
- Az API-típusok a szerződésből: `pnpm api-tipusok`; kézzel írt API-típus nincs
- Minden hívás az `src/api/kliens.ts` `api` kliensén át; a hibák RFC 9457 szerint, mezőnként a mezők mellett
- Időpont csak Europe/Budapest zónában (src/ido.ts); a böngésző időzónájára építeni tilos
- Akadálymentesség (NFR-02): címkézett mezők, szöveges hiba, fókusz a hibaösszegzőn, állapot nem csak színnel; új nézethez axe-teszt
- A felületen elrejtett gomb nem jogosultság: a backend mindig ellenőriz

## Integrációk (10. modul, SPEC 002)
- Értesítés csak az `Ertesito` interfészen át, a kérés tranzakciójában (kimenő sor, ADR-0005); közvetlen SMTP-hívás a kérésben tilos
- A naplóba címzett és levéltartalom nem kerül (REQ-091)
- Az MCP-szerver (app/mcp_szerver.py) csak a nyilvános adatokat éri el; írási eszközt nem kap
- A widget (web/src/widget) csak a nyilvános API-t olvassa; a tartalmat szövegként szúrja be
