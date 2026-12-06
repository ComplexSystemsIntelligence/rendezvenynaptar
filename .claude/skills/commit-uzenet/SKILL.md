---
name: commit-uzenet
description: Commitüzenetet javasol az előkészített (staged) változásokból a projekt Conventional Commits formátumában. Használd, ha commitüzenet, commitjavaslat vagy a változások egysoros összefoglalója kell, vagy ha a felhasználó azt kéri, hogy „commitolj”, „írd meg az üzenetet”.
argument-hint: "[nem kötelező: követelményazonosító vagy rövid megjegyzés]"
allowed-tools: Bash(git diff *) Bash(git status)
---

# Commitüzenet a projekt formátumában

## Az előkészített változások
!`git diff --staged --stat`

!`git diff --staged`

## Feladat
Írj **egy** commitüzenet-javaslatot a fenti változásokból. Ne commitolj: a commitot az ember hagyja jóvá és végzi el.

## Formátum
- Első sor: `típus(hatókör): rövid leírás` – legfeljebb 72 karakter, magyarul, felszólító vagy tárgyszerű alakban, pont nélkül.
- Típusok: `feat` (új funkció), `fix` (hibajavítás), `docs` (dokumentáció), `test`, `refactor`, `chore` (karbantartás, beállítás).
- Hatókör: a fő érintett rész (`docs`, `spec`, `claude`, `env`, később `api`, `web`); ha követelményazonosító tartozik hozzá, az kerüljön ide (`feat(REQ-010): …`).
- Ha a változás nem magától értetődő, üres sor után legfeljebb három rövid sorban a miért, nem a mit.
- Argumentum: $ARGUMENTS – ha követelményazonosító, használd hatókörként; ha megjegyzés, vedd figyelembe a miért-részben.

## Ha valami nincs rendben
- Ha nincs előkészített változás, írd ki: „Nincs előkészített változás (git add …)”, és állj meg.
- Ha a változás két, egymástól független dolgot tartalmaz, ne írj közös üzenetet: javasold a szétbontást (melyik fájl melyik commitba).
- Ha titoknak látszó érték van a változásban, ne írj üzenetet: jelezd, és állj meg.

## Kimenet
Csak a javasolt üzenet egy kódblokkban, alatta egy mondat arról, miért ezt a típust választottad.
