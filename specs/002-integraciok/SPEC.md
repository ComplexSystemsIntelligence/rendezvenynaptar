# SPEC 002: Integrációk – értesítések, emlékeztető, iCal, beágyazható naptár, MCP, egyetemi bejelentkezés

Állapot: **mintamegoldás – jóváhagyva (J1)** · Jóváhagyta: dr. Abonyi János, 2026-12-05 · Módosítva: 2026-12-05 (K-03, K-08, K-09 döntések)
Kockázati osztály: **R2** (hitelesítés, külső rendszerek) · Kapcsolódó: SPEC 001 (REQ-021, -024, -026, -027, -050), ADR-0003, ADR-0005

## 1. Cél
A SPEC 001 rendszere a külvilággal kapcsolódik össze: az értesítések valóban elmennek, a rendezvények
naptárprogramokba és a kari honlapokra kerülnek, MI-ágensek is lekérdezhetik őket, a munkatársak pedig
az egyetemi azonosítással lépnek be.

## 2. Hatókör és nem cél
Hatókör: e-mail-értesítések háttérfolyamattal; emlékeztető (REQ-026); iCal-előfizetés; beágyazható
naptár (widget); csak olvasó MCP-szerver; OpenID Connect-bejelentkezés. **Nem cél:** push értesítés
(11. modul), kétirányú naptárszinkron, hírlevél (K-06).

## 3. Követelmények (EARS, MoSCoW)
- REQ-090 [M] Amikor a rendszer értesítést állít elő, azt az állapotváltással azonos tranzakcióban rögzíti, és egy háttérfolyamat küldi el; sikertelen küldésnél legfeljebb hat alkalommal, növekvő várakozással újrapróbálja.
- REQ-091 [M] A rendszer a naplóba értesítés címzettjét és tartalmát nem írja (NFR-03).
- REQ-026 (SPEC 001) [S] 3 munkanap után (K-03 eldöntve; `EMLEKEZTETO_MUNKANAP=3` az alapérték); beküldésenként legfeljebb egy emlékeztető megy.
- REQ-101 [M] A rendszer a nyilvános rendezvényeket iCalendar-formátumban (RFC 5545) is közzéteszi, szervezeti egységre és rendezvénytípusra szűrhetően.
- REQ-102 [M] Az iCal-esemény azonosítója rendezvényenként állandó, így a naptárprogram a változást frissítésként kezeli.
- REQ-103 [M] Lemondott rendezvény az iCal-ban `STATUS:CANCELLED` jelöléssel szerepel.
- REQ-110 [M] A rendszer beágyazható naptárelemet ad, amelyet bármely honlap egy HTML-elemmel és egy szkripttel helyez el, szervezeti egység és rendezvénytípus szerinti szűréssel és darabszámmal.
- REQ-111 [M] A beágyazott naptár csak a nyilvános API-t olvassa; a nyilvános API bármely eredetről olvasható böngészőből (CORS: `*`, csak GET, süti nélkül) – K-08 eldöntve.
- REQ-120 [S] A rendszer csak olvasó MCP-szervert ad, amellyel MI-ágens a nyilvános rendezvények között kereshet, egység és típus szerint is; helyben (stdio) és távolról (Streamable HTTP, `/mcp`) is elérhető – K-09 eldöntve.
- REQ-122 [M] A távoli MCP-végpont hitelesítés nélkül, csak a nyilvános adatokat adja, és a nyilvános API sebességkorlátja vonatkozik rá.
- REQ-121 [M] Az MCP-szerver ugyanazokat az adatokat adja, mint a nyilvános API, személyes adat nélkül.
- REQ-050 (SPEC 001) [M] OpenID Connect, kódcsere PKCE-vel; a szolgáltató tokenjét a rendszer nem tárolja.
- NFR-04 (SPEC 001) A nyilvános API sebességkorlátja kliensenként percenként 120 kérés (technikai alapérték, PLAN 002); túllépéskor 429 és Retry-After.

## 4. Elfogadási kritériumok
- AC-090a (REQ-090) Adott egy beküldés, amelynek tranzakciója a végén hibával visszagörgetődik; akkor a jóváhagyók nem kapnak értesítést.
- AC-090b (REQ-090) Adott egy értesítés, amelynek küldése egyszer elbukik; a következő futáskor (a várakozás leteltével) elmegy, és kétszer nem megy el.
- AC-026a (REQ-026) N=3 mellett egy hétfőn beküldött rendezvényről csütörtökön még nem, pénteken igen megy emlékeztető, és szombaton nem megy újra.
- AC-101a (REQ-101) Adott egy jóváhagyott nyilvános rendezvény; az `/api/public/events.ics` válasza érvényes VCALENDAR, benne a rendezvény UTC-időpontokkal.
- AC-103a (REQ-103) Adott egy lemondott, korábban jóváhagyott rendezvény; az iCal-ban `STATUS:CANCELLED`.
- AC-111a (REQ-111) Bármely eredetről érkező böngészős GET-kérés CORS-engedélyt kap, sütit nem; módosító kérés (POST) nem kap engedélyt.
- AC-110a (REQ-110) Adott két típusú rendezvény; a `tipus` attribútummal beágyazott naptár csak az egyiket mutatja.
- AC-122a (REQ-122) A távoli MCP-végpont MCP-kliensként elérhető, és a keresés eredménye megegyezik a helyi szerverével.
- AC-121a (REQ-121) Az MCP-eszköz válaszában nincs felelős neve vagy e-mail-címe.
- AC-050b (REQ-050) Ha a szolgáltató nem ad ellenőrzött e-mail-címet, a bejelentkezés 401-gyel elutasítva.

## 5. Nyitott kérdések
Eldöntve (2026-12-05, dr. Abonyi János): **K-03** 3 munkanap; **K-08** bárhonnan beágyazható, szűrés szervezeti egységre és rendezvénytípusra; **K-09** az MCP-szerver távolról is elérhető.

- K-03b (SPEC 001) Számítanak-e az ünnepnapok munkanapnak? — felelős: a jóváhagyók képviselője
- K-10 (SPEC 001) A rendezvénytípusok listája és karbantartója — felelős: kommunikációs iroda
