---
name: spec-ellenorzes
description: A rendezvénynaptár egy fejlesztési ágának összevetése a specifikációval pull request előtt – követelmény–teszt lefedettség, REQ-hivatkozás a tesztekben, szerződés, migráció, nyitott kérdések. Használd, ha egy SPEC-hez tartozó megvalósítás elkészült, vagy a felhasználó azt kérdezi, megfelel-e az ág a specifikációnak.
argument-hint: "[a SPEC mappája, pl. specs/005-mobil]"
allowed-tools: Read Grep Glob Bash(git diff *) Bash(git log *) Bash(make lefedettseg)
---

# Az ág összevetése a specifikációval

## Az ág állapota

Változott fájlok a main ághoz képest:
!`git diff --stat main...HEAD`

Commitok:
!`git log --oneline main..HEAD`

## Feladat

A vizsgált specifikáció: $ARGUMENTS. Ha nincs megadva, az ág nevéből (`feature/<azonosító>-<név>`) keresd meg a `specs/<azonosító>-*/SPEC.md` fájlt; ha így sem egyértelmű, kérdezz rá.

Fájlt ne módosíts. Minden megállapításhoz fájl:sor hivatkozás tartozzon; amit nem tudsz ellenőrizni, azt így nevezd meg.

1. **Állapot.** A SPEC.md állapotsora „jóváhagyva”? Ha nem, állj meg: jóváhagyatlan specifikációhoz nincs mit összevetni.
2. **Lefedettség.** Futtasd: `make lefedettseg`. A vizsgált SPEC minden [M] követelményéhez tartozzon teszt. A részleges lefedettséget (az `api/scripts/lefedettseg.py` RESZLEGES szótára) idézd az indoklással együtt.
3. **Hivatkozás a tesztekben.** Az ágon új vagy módosított tesztek nevében vagy docstringjében szerepel-e a REQ- vagy AC-azonosító?
4. **Szerződés.** Ha az ág új végpontot vagy választ vezet be az `api/app/` alatt, módosult-e vele a `docs/api/openapi.yaml` is (ADR-0004)? Van-e minden új végponthoz 401-teszt?
5. **Migráció.** Ha a modellek változtak, van-e új Alembic-migráció, és van-e működő `downgrade` lépése?
6. **Kitalált szabály.** Dönt-e a kód olyan kérdésben (szám, határidő, jogosultság, kivétel), amely a SPEC-ben nyitott kérdés (K-…), vagy amely a SPEC-ben nem szerepel?
7. **Hatókör.** Van-e olyan változás, amely egyik követelményhez sem köthető, vagy a SPEC „Nem cél” szakaszába esik?

## Kimenet

Egyetlen táblázat: `| # | szempont | megállapítás | hely | teendő |`, alatta egy mondat: készen áll-e az ág a pull requestre. A döntés a fejlesztőé; te csak jelzel.
