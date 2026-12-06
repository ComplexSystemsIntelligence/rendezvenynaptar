# Rendezvénynaptár
Egyetemi rendezvénynaptár, „A vibe codingtól az ágensalapú szoftverfejlesztésig” tankönyv mintaprojektje.
Projektleírás: @docs/mintaprojekt.md · Alapelvek: @docs/alapelvek.md

## Parancsok
- Minden parancs a fejlesztői konténerben (bash) fut: .devcontainer/, VS Code: „Reopen in Container”
- Adatbázis: `docker compose up -d` (PostgreSQL 17, localhost:5432); a .env-et ember tölti ki a .env.example alapján
- Beállítások ellenőrzése: `python3 -m json.tool .claude/settings.json`
- Hookok tesztje: `python3 -m unittest discover -s .claude/hooks -p "test_*.py"`
- Alkalmazáskód még nincs; az api/, web/, mobile/ parancsai az elkészülésükkor kerülnek ide

## Munkarend
- Több fájlt érintő vagy bizonytalan feladat: előbb felderítés és terv plan módban; szerkeszteni a jóváhagyott terv után
- „Kész” = a fenti ellenőrzések lefutottak, és a kimenetüket megmutattad; a .claude/ változásainál a Stop-hook kikényszeríti
- Commit előtt: független átnézés az atnezo alágenssel; üzenetjavaslat: /commit-uzenet; a commitot az ember végzi
- Új funkció előtt specifikáció: specs/<azonosító>-<név>/SPEC.md (/fejlesztoi-keszlet:spec-interview); sablonok: docs/templates/
- Ág: feature/<azonosító>-<rövid-név>; a main ágra közvetlenül soha
- Commit: Conventional Commits, REQ-hivatkozással, pl. `docs(spec): …`, `feat(REQ-010): …`
- A Claude Code mezőneveit és parancsait a claude-code-docs MCP-szerverből vagy a code.claude.com/docs oldalról ellenőrizd, ne emlékezetből

## Szabályok
- Üzleti szabályt (szám, határidő, jogosultság, kivétel) nem találunk ki: ami nem a termékgazdától jön, az nyitott kérdés
- A specifikáció jóváhagyott állapotát csak ember állíthatja be
- A .env és a .env.* fájlokat tiltó szabály és a titokvedelem hook védi; ne próbáld megkerülni, kérdezz

## Buktatók
- A .claude/ JSON-fájljaiban nincs megjegyzés és záró vessző; hibás fájlnál a hookok csendben kiesnek
- A .devcontainer/devcontainer.json viszont megjegyzést is tartalmazhat (JSONC): ott ne a json.tool legyen a próba
