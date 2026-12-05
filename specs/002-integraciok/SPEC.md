# SPEC 002: Integrációk – értesítések, emlékeztető, iCal, beágyazható naptár, MCP, egyetemi bejelentkezés

Állapot: **mintamegoldás – jóváhagyva (J1)** · Jóváhagyta: dr. Abonyi János, 2026-12-05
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
- REQ-026 (SPEC 001) [S] a K-03 döntéséig beállítással kapcsolható (`EMLEKEZTETO_MUNKANAP`); beküldésenként legfeljebb egy emlékeztető megy.
- REQ-101 [M] A rendszer a nyilvános rendezvényeket iCalendar-formátumban (RFC 5545) is közzéteszi, szervezeti egységre szűrhetően.
- REQ-102 [M] Az iCal-esemény azonosítója rendezvényenként állandó, így a naptárprogram a változást frissítésként kezeli.
- REQ-103 [M] Lemondott rendezvény az iCal-ban `STATUS:CANCELLED` jelöléssel szerepel.
- REQ-110 [M] A rendszer beágyazható naptárelemet ad, amelyet a kari honlap egy HTML-elemmel és egy szkripttel helyez el, egységszűréssel és darabszámmal.
- REQ-111 [M] A beágyazott naptár csak a nyilvános API-t olvassa, és csak a beállított eredetekről (CORS) érhető el böngészőből.
- REQ-120 [S] A rendszer csak olvasó MCP-szervert ad, amellyel MI-ágens a nyilvános rendezvények között kereshet.
- REQ-121 [M] Az MCP-szerver ugyanazokat az adatokat adja, mint a nyilvános API, személyes adat nélkül.
- REQ-050 (SPEC 001) [M] OpenID Connect, kódcsere PKCE-vel; a szolgáltató tokenjét a rendszer nem tárolja.
- NFR-04 (SPEC 001) A nyilvános API sebességkorlátja kliensenként percenként 120 kérés (technikai alapérték, PLAN 002); túllépéskor 429 és Retry-After.

## 4. Elfogadási kritériumok
- AC-090a Adott egy beküldés, amelynek tranzakciója a végén hibával visszagörgetődik; akkor a jóváhagyók nem kapnak értesítést.
- AC-090b Adott egy értesítés, amelynek küldése egyszer elbukik; a következő futáskor (a várakozás leteltével) elmegy, és kétszer nem megy el.
- AC-026a (SPEC 001) N=3 mellett egy hétfőn beküldött rendezvényről csütörtökön még nem, pénteken igen megy emlékeztető, és szombaton nem megy újra.
- AC-101a Adott egy jóváhagyott nyilvános rendezvény; az `/api/public/events.ics` válasza érvényes VCALENDAR, benne a rendezvény UTC-időpontokkal.
- AC-103a Adott egy lemondott, korábban jóváhagyott rendezvény; az iCal-ban `STATUS:CANCELLED`.
- AC-111a Egy nem engedélyezett eredetről érkező böngészős kérés nem kap CORS-engedélyt.
- AC-121a Az MCP-eszköz válaszában nincs felelős neve vagy e-mail-címe.
- AC-050b Ha a szolgáltató nem ad ellenőrzött e-mail-címet, a bejelentkezés 401-gyel elutasítva.

## 5. Nyitott kérdések
- K-03 (SPEC 001) Hány munkanap után menjen emlékeztető; számítanak-e az ünnepnapok? — felelős: a jóváhagyók képviselője
- K-08 Mely kari honlapok (eredetek) ágyazhatják be a naptárat? — felelős: kommunikációs iroda
- K-09 Kell-e az MCP-szervert távoli (HTTP) elérésre is közzétenni, vagy elég a helyi használat? — felelős: informatikai igazgatóság
