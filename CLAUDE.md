# Rendezvénynaptár
Egyetemi rendezvénynaptár, a „Vibe coding és hatékony szoftverfejlesztés MI-ágensekkel” tankönyv mintaprojektje.
Projektleírás: @docs/mintaprojekt.md · Alapelvek: @docs/alapelvek.md

## Állapot
A projekt specifikációs fázisban van: kód még nincs. A tervezett technológia: FastAPI + PostgreSQL
backend (api/), React + TypeScript frontend (web/), Expo-alkalmazás (mobile/). A parancsok a megfelelő
modulban kerülnek ide.

## Munkarend
- Új funkció előtt: specs/<azonosító>-<név>/SPEC.md (/fejlesztoi-keszlet:spec-interview), jóváhagyás után PLAN.md
- Sablonok: docs/templates/ – SPEC, PLAN, TASKS, ADR, PR
- Ág: feature/<azonosító>-<rövid-név>; a main ágra közvetlenül soha
- Commit: Conventional Commits, REQ-hivatkozással, pl. `docs(spec): …`, `feat(REQ-010): …`

## Szabályok a specifikációhoz
- Üzleti szabályt (szám, határidő, jogosultság, kivétel) nem találunk ki: ami nem a termékgazdától jön, az nyitott kérdés
- A specifikáció jóváhagyott állapotát csak ember állíthatja be
