# Rendezvénynaptár
Egyetemi rendezvénynaptár, a „Vibe coding és hatékony szoftverfejlesztés MI-ágensekkel” tankönyv mintaprojektje.
Projektleírás: @docs/mintaprojekt.md · Alapelvek: @docs/alapelvek.md

## Környezet
- Fejlesztői konténer: .devcontainer/ (Python 3.12, Node.js 22, gh, Claude Code) – VS Code: „Reopen in Container”
- Adatbázis: `docker compose up -d` (PostgreSQL 17, localhost:5432); kapcsolat: .env.example alapján .env
- Szerkezet: api/ (FastAPI, 8. modul); tervezett: web/ (React + TypeScript), mobile/ (Expo)

## Parancsok (Makefile)
- `make db` · `make migracio` · `make api` (http://localhost:8000/docs)
- `make test-api` – pytest a rendezveny_teszt adatbázison; `make lint-api` – ruff
- PR előtt: `make ellenorzes` (lint + teszt)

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
