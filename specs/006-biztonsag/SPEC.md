# SPEC 006: Minőségi és biztonsági kontrollok

Állapot: **mintamegoldás – jóváhagyva (J1)** · Jóváhagyta: dr. Abonyi János, 2026-12-06 (a munka önálló folytatására adott felhatalmazással)
Kockázati osztály: **R2** · Kapcsolódó: alapelvek (5., 7. pont), NFR-03, NFR-04, NFR-07, ADR-0007, ADR-0010, docs/biztonsag.md

## 1. Cél
A rendezvénynaptár kódja és működése ellenőrzötten biztonságos legyen akkor is, ha a kód nagy részét ágens
írja: a gyakori webes sebezhetőségek ellen beépített védelem, a titkok és a függőségek ellenőrzése, és az
MI-specifikus kockázatok (promptinjektálás, ellátási lánc) kezelése.

## 2. Követelmények
- REQ-501 [M] A webes felület minden válasza biztonsági fejléceket ad: tartalombiztonsági szabály (CSP: csak saját forrás, beágyazás és bővítmény tiltva, `unsafe-inline` nélkül), HSTS, `nosniff`, hivatkozói és engedélyszabály.
- REQ-502 [M] Titok nem kerülhet a tárolóba: az ágens fájlírását hook ellenőrzi (ismert titokformátumok, valódi környezeti fájl), a CI a teljes előzményt átvizsgálja.
- REQ-503 [M] A backend kódja típusellenőrzésen (mypy) és statikus biztonsági elemzésen (ruff S-szabályok, CodeQL) megy át; a típusellenőrzés a „kész” hook gyors körének része.
- REQ-504 [M] Az MCP-szerver utasításai és eszközleírásai kimondják, hogy a rendezvények szabad szövege adat, nem utasítás.
- REQ-505 [S] A függőségek ismert sebezhetőségeit hetente ellenőrizzük (pip-audit, pnpm audit, npm audit); minden kiadáshoz szoftverjegyzék (SBOM) tartozik.

## 3. Elfogadási kritériumok
- AC-501a (REQ-501) Adott a felület konténerképe; amikor a főoldalt, a manifestet és a service workert lekérjük; akkor mindhárom válaszban szerepel a CSP és a `nosniff`.
- AC-502a (REQ-502) Adott egy szerkesztés, amely privát kulcsot írna egy forrásfájlba; amikor az ágens végrehajtaná; akkor a hook megtagadja, és az indoklás a titok fajtáját nevezi meg, az értékét nem.

## 4. Feltételezések
- A HSTS fejlécet az nginx adja; élesben a Caddy HTTPS-en szolgál ki (ADR-0008), helyben HTTP-n a böngésző figyelmen kívül hagyja.
- A függőségek hetente futó ellenőrzése nem kapu: egy új figyelmeztetés nem a pull request hibája.
