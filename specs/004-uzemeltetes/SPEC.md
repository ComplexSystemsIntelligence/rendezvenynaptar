# SPEC 004: Élesítés és üzemeltetés

Állapot: **mintamegoldás – jóváhagyva (J1)** · Jóváhagyta: dr. Abonyi János, 2026-12-06 (K-15…K-17) · Kockázati osztály: **R2** (éles adat, személyes adat a felhőben)
Kapcsolódó: SPEC 001 (NFR-01, NFR-03), ADR-0005, ADR-0007, ADR-0008, docs/uzemeltetes.md

## 1. Cél
A rendezvénynaptár élesben is ellenőrizhetően működjön: a platform tudja, mikor fogadhat forgalmat egy
példány; a hibák egy kérésazonosítóval visszakereshetők; a lassulás és az értesítések akadozása riasztást
ad, mielőtt a felhasználók jeleznék; és egy adatvesztés után az adatbázis bizonyítottan visszaállítható.

## 2. Hatókör
Benne: állapot-ellenőrzés, strukturált napló, metrikák, riasztási szabályok, mentés–visszaállítás próba,
telepítés egy virtuális gépen (`compose.eles.yaml`), napi mentés, üzemeltetési kézikönyv.
Nem része: ügyelet és vállalt szolgáltatási szint (K-16), külön megfigyelő kiszolgáló élesben (K-16),
elosztott nyomkövetés (OpenTelemetry – akkor, ha a rendszer több szolgáltatásra bomlik).

## 3. Követelmények
- REQ-301 [M] A rendszer külön végponton jelzi, hogy a folyamat él (`/api/health`, adatbázis nélkül), és hogy kiszolgálhat-e (`/api/ready`: elérhető adatbázis és a kód migrációs fején álló séma); az utóbbi hibánál 503-at ad, kapcsolati adat nélkül.
- REQ-302 [M] A rendszer minden kéréshez kérésazonosítót rendel (érvényes bejövő `X-Request-ID` esetén azt), a válaszban visszaadja, és élesben soronként egy JSON-objektumként naplóz; a hozzáférési sor az útvonal mintáját tartalmazza, lekérdezési paramétert és személyes adatot nem (NFR-03).
- REQ-303 [M] A rendszer Prometheus-formátumban közli a kérések számát, hibáit és kiszolgálási idejét útvonalminta szerint, valamint a kimenő értesítések sorának állapotát; a végpont csak tokennel olvasható, token nélkül nem létezik.
- REQ-304 [M] A tároló riasztási szabályokat tartalmaz az elérhetetlenségre, a hibaarányra, az NFR-01 megsértésére és az értesítések akadozására; mindegyikhez az üzemeltetési kézikönyvben teendő tartozik.
- REQ-305 [M] A mentésből való visszaállítás egy szkripttel kipróbálható (mentés, visszaállítás ideiglenes adatbázisba, a sorok és a séma összevetése, időmérés); a CI minden futáskor lefuttatja.
- REQ-306 [M] A rendszer a felügyelt adatbázis `postgres://` alakú kapcsolati címével is működik.
- REQ-308 [M] A rendszer egy virtuális gépen, egyetlen Compose-leírással telepíthető (adatbázis, API, munkás, felület, HTTPS); az adatbázis kívülről nem érhető el; leállás után a konténerek újraindulnak.
- REQ-309 [M] A rendszer naponta logikai mentést készít, dátummal ellátott fájlba; mentést nem töröl (K-17).
- ~~REQ-307~~ (előnézeti környezet pull requestenként) – a K-15 döntésével megszűnt: a virtuális gépen egy éles környezet fut.

## 4. Elfogadási kritériumok
- AC-301a (REQ-301) Adott egy adatbázis, amelyen a legutóbbi migráció nem futott le; amikor a platform a `/api/ready` címet kérdezi; akkor 503 a válasz, a várt és a tényleges séma megnevezésével.
- AC-302a (REQ-302) Adott egy kérés `?email=…` paraméterrel; amikor a rendszer naplózza; akkor a naplóban sem az e-mail-cím, sem a konkrét azonosító nem szerepel, a kérésazonosító igen.
- AC-303a (REQ-303) Adott egy függő értesítés; amikor a metrikákat tokennel lekérik; akkor `rn_kimeno_fuggo 1` szerepel, címzett nélkül.
- AC-305a (REQ-305) Adott a tesztadatbázis; amikor a próba lefut; akkor a visszaállított adatbázis sorai és sémája megegyezik a forráséval.

## 5. Nem funkcionális követelmények
- NFR-06 Adatlokáció: a K-15 döntése szerint a gép helye nem szempont; az adatvédelmi vonatkozást a K-18 rögzíti.
- NFR-07 Titkok: titok nem kerül a tárolóba, a képbe és a naplóba; a platform titoktára tárolja.

## 6. Lezárt kérdések
- K-15 lezárva (2026-12-06, termékgazda): a rendszer **egy virtuális gépen** fut; a gép helye nem szempont. → REQ-308, ADR-0008.
- K-16 lezárva (2026-12-06, termékgazda): a rendszer **nem üzemkritikus, maradjon egyszerű**: nincs ügyelet, nincs vállalt rendelkezésre állás, nincs külön megfigyelő kiszolgáló. Élesben a konténerek újraindulása és a napi „Éles ellenőrzés” elég; a metrikák és a riasztási szabályok helyben, igény szerint használhatók.
- K-17 lezárva (2026-12-06, termékgazda): a mentéseket **örökre megőrizzük**. → REQ-309.

## 7. Nyitott kérdések
- K-18 A mentések személyes adatot is tartalmaznak (a felelősök neve, e-mail-címe), az adatbázisból törölt adatot is. Az örök megőrzést és a gép helyét az adatvédelmi tisztviselő is lássa (GDPR 5. cikk (1) e) pont: korlátozott tárolhatóság). — felelős: termékgazda, adatvédelmi tisztviselő
