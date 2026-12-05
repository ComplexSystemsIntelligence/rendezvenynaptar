# Rendezvénynaptár
Egyetemi rendezvénynaptár, a „Vibe coding és hatékony szoftverfejlesztés MI-ágensekkel” tankönyv mintaprojektje.
Projektleírás: @docs/mintaprojekt.md · Alapelvek: @docs/alapelvek.md

## Környezet
- Fejlesztői konténer: .devcontainer/ (Python 3.12, Node.js 22, gh, Claude Code) – VS Code: „Reopen in Container”
- Adatbázis: `docker compose up -d` (PostgreSQL 17, localhost:5432); kapcsolat: .env.example alapján .env
- Tervezett szerkezet: api/ (FastAPI), web/ (React + TypeScript), mobile/ (Expo); a parancsok modulonként kerülnek ide

## Munkarend
- Új funkció előtt: specs/<azonosító>-<név>/SPEC.md (/fejlesztoi-keszlet:spec-interview), jóváhagyás után PLAN.md
- Sablonok: docs/templates/ – SPEC, PLAN, TASKS, ADR, PR
- Ág: feature/<azonosító>-<rövid-név>; a main ágra közvetlenül soha
- Commit: Conventional Commits, REQ-hivatkozással, pl. `docs(spec): …`, `feat(REQ-010): …`

## Szabályok a specifikációhoz
- Üzleti szabályt (szám, határidő, jogosultság, kivétel) nem találunk ki: ami nem a termékgazdától jön, az nyitott kérdés
- A specifikáció jóváhagyott állapotát csak ember állíthatja be
