# ADR-0006: Közös karbantartás – a jóváhagyási munkafolyamat kivezetése
Dátum: 2026-12-05 · Állapot: elfogadott · **Felváltja** a PLAN 001 jóváhagyási állapotgépét (REQ-020…025)

## Kontextus
A termékgazda döntése szerint (SPEC 003) bármely munkatárs felvehet, módosíthat és közzétehet rendezvényt,
jóváhagyás nélkül. A meglévő rendszerben öt állapot és egységenkénti jóváhagyói szerepkör van, a rendezvények
egy része már „beküldött” vagy „visszaküldött” állapotban áll.

## Döntés
- Az állapotgép három állapotra egyszerűsödik: `piszkozat` → `kozzetett` → (`lemondott`); visszavonás:
  `kozzetett` → `piszkozat`. A meglévő adatok migrációja: `jovahagyott` → `kozzetett`;
  `bekuldott`, `visszakuldott` → `piszkozat` (a napló bejegyzései ugyanígy).
- Jogosultság: módosítani és közzétenni bármely bejelentkezett munkatárs tud, aki a rendezvényt látja (REQ-042
  marad); a felelősséget a teljes napló adja (REQ-202), nem a szerepkör.
- A `jovahagyo` szerepkör értéke az adatbázisban megmarad (visszafelé kompatibilitás), de nem ad jogot.
- Típus helyett témák és campusok többes kapcsolótáblákkal; a SPEC 001 REQ-006 típuslistája megszűnik.
- Háttérdokumentumok fájltárban (helyben könyvtár, élesben objektumtár – 16. modul), csak bejelentkezve,
  mindig letöltésként (`Content-Disposition: attachment`), engedélyezett típuslistával és méretkorláttal.

## Megfontolt alternatívák
- **A jóváhagyás megtartása csak nyilvános rendezvényeknél:** kisebb kockázat a honlapon, de a termékgazda
  kifejezetten jóváhagyás nélküli működést kért.
- **Az állapotgép érintetlenül hagyása, automatikus jóváhagyással:** kevesebb kódváltozás, de félrevezető
  állapotnevek és halott kód maradna.

## Következmények
- A nyilvános felületen megjelenő tartalomért a közzétevő felel; a visszaélés ellen a napló és a gyors
  visszavonás véd. Érdemes figyelni, kell-e utólagos moderálás (új nyitott kérdés lehet).
- Az emlékeztető (REQ-026) tárgytalanná vált (K-11).
- A 6–11. modul jóváhagyási anyaga a korábbi címkéken (m06…m10) érvényes; ez az ADR a változáskezelés példája.

## MI-közreműködés
A tervezetet Claude Code készítette a termékgazda válaszai alapján; jóváhagyta: dr. Abonyi János.

## Kiegészítés (2026-12-05, K-13)

A termékgazda döntése: „mindenki mindent szerkeszthet”. Bejelentkezve minden rendezvény látható és szerkeszthető,
az egységen belüli is (REQ-210); a láthatóság csak a nyilvános felületekre (nyilvános API, iCal, widget, MCP) vonatkozik.
Az egységtagság (szervező szerepkör) így a rendezvényekre nincs hatással; a kommunikációs és az egységgazdai
szerepkör marad. Nyitott: K-14 (az „egyetemi” és az „egységen belüli” láthatóság megkülönböztetése).
