# Termékbacklog

A backlog a rendezvénynaptár még meg nem valósított igényeinek rendezett listája. Gazdája a termékgazda: ő dönt a sorrendről, a prioritásról és arról, mi kerül be. A tételeket ágens is javasolhatja és pontosíthatja, de a backlogba csak a termékgazda jóváhagyásával kerülnek. A tételek forrása a [projektleírás](mintaprojekt.md); a tevékenységek szerinti áttekintés a [történettérképen](tortenetterkep.md) van.

## Termékcél

Az egyetem rendezvényei egy helyen, jóváhagyva és időben jelenjenek meg a honlapon és mobilon, a média- és szervezési igények pedig a rendezvénnyel együtt, felelőssel és határidővel érkezzenek.

## Az első kiadás célja

Egy rendezvény végigjárja a teljes utat: a szervező rögzíti az igényeivel együtt, a jóváhagyó jóváhagyja, a látogató a nyilvános naptárban és API-ban látja, a kommunikációs munkatárs pedig a feladatlistáján a médiaigényt.

## Jelölések

- **Prioritás (MoSCoW):** M – kell (must), S – kellene (should), C – lehetne (could), W – most nem (won't have this time).
- **Kockázati osztály:** R0 felfedező, R1 standard, R2 kritikus (szerepkör, jogosultság, személyes adat, hitelesítés, migráció). Az osztály dönti el, milyen mélységű specifikáció és hány jóváhagyás kell (lásd [definition-of-done.md](definition-of-done.md)).
- **Kidolgozás:** a modul, amelyben a tétel specifikációja és megvalósítása készül.

## 1. kiadás – a jóváhagyott rendezvény a nyilvános naptárban

| Az. | Történet | Pr. | Kock. | Kidolgozás |
|:--|:--|:-:|:-:|:--|
| B-01 | Szervezőként rögzíteni szeretném a rendezvényt (cím, kezdés, befejezés, helyszín, szervező egység, láthatóság, felelős), hogy minden adata egy helyen legyen. | M | R1 | 6. modul |
| B-02 | Szervezőként szervezési igényeket szeretnék rögzíteni (helyszín, technika, ellátás, egyéb) felelőssel és határidővel, hogy semmi ne maradjon el. | M | R1 | 6. modul |
| B-03 | Szervezőként fotós-, videós-, sajtóközlemény- és közösségimédia-igényt szeretnék rögzíteni, hogy a kommunikációs iroda időben tudjon róla. | M | R1 | 6. modul |
| B-04 | Szervezőként be szeretném küldeni a rendezvényt jóváhagyásra, hogy a jóváhagyás után megjelenjen a naptárban. | M | R2 | 6. modul |
| B-05 | Jóváhagyóként jóvá szeretném hagyni vagy indoklással vissza szeretném küldeni az egységem rendezvényeit, hogy csak ellenőrzött rendezvény jelenjen meg. | M | R2 | 6. modul |
| B-06 | Látogatóként a nyilvános rendezvényeket lista- és havi nézetben, egységre szűrve szeretném böngészni, hogy megtaláljam, ami érdekel. | M | R1 | 6. modul |
| B-07 | A honlap szerkesztőjeként csak olvasható nyilvános API-t szeretnék, hogy a honlap a naptárból töltse a rendezvényeket. | M | R1 | 6. modul |
| B-08 | Munkatársként bejelentkezés után az egyetemi belső rendezvényeket is látni szeretném, a látogató viszont ne lássa őket. | M | R2 | 6. modul |
| B-09 | Kommunikációs munkatársként a médiaigényeket feladatlistán szeretném befogadni, elutasítani és lezárni. | M | R1 | 6. modul |
| B-11 | Egységgazdaként ki szeretném osztani és vissza szeretném vonni az egységem szerepköreit. | M | R2 | 6. modul |
| B-12 | Szervezőként le szeretném mondani a rendezvényt, hogy a nyilvános naptárban „elmarad” jelöléssel szerepeljen. | M | R1 | 6. modul |

## 2. kiadás – kapcsolódás a külvilághoz

| Az. | Történet | Pr. | Kock. | Kidolgozás |
|:--|:--|:-:|:-:|:--|
| B-10 | Munkatársként az egyetemi azonosítómmal szeretnék belépni, külön jelszó nélkül. (Addig fejlesztői azonosítás.) | M | R2 | 10. modul |
| B-14 | Jóváhagyóként és szervezőként e-mailt szeretnék kapni a beküldésről, a jóváhagyásról és a visszaküldésről. | M | R1 | 10. modul |
| B-15 | Jóváhagyóként emlékeztetőt szeretnék kapni, ha egy beküldött rendezvényről sokáig nem döntöttem. (A határidő: nyitott kérdés a termékgazdának.) | S | R1 | 10. modul |
| B-20 | Munkatársként fel szeretnék iratkozni a naptárra a saját naptárprogramomban, egységre szűrve. | M | R1 | 10. modul |
| B-21 | Kari honlap szerkesztőjeként egy HTML-elemmel szeretném beágyazni a kar rendezvényeit. | M | R1 | 10. modul |
| B-22 | Egy MI-asszisztens használójaként szeretném, ha az asszisztens a nyilvános rendezvények között kereshetne. | S | R1 | 10. modul |

## 3. kiadás – mobilon

| Az. | Történet | Pr. | Kock. | Kidolgozás |
|:--|:--|:-:|:-:|:--|
| B-30 | Látogatóként telepíteni szeretném a naptárat a telefonomra, és hálózat nélkül is olvasni a legutóbb betöltött rendezvényeket. | M | R1 | 11. modul |
| B-31 | Látogatóként mobilalkalmazásban szeretném látni a közelgő rendezvényeket, campus szerint szűrve. | M | R1 | 11. modul |
| B-32 | Látogatóként értesítést szeretnék kapni, ha egy követett rendezvény elmarad vagy megváltozik. | M | R2 | 11. modul |

## Nyilvános indulás előtt

| Az. | Történet | Pr. | Kock. | Kidolgozás |
|:--|:--|:-:|:-:|:--|
| B-40 | Üzemeltetőként látni szeretném, hogy a rendszer él és kiszolgál, a hibákat vissza tudjam keresni, és az adatbázist bizonyítottan vissza tudjam állítani. | M | R2 | 15. modul |

## Később, ha kell

| Az. | Történet | Pr. | Kock. | Kidolgozás |
|:--|:--|:-:|:-:|:--|
| B-13 | Szervezőként figyelmeztetést szeretnék, ha ugyanarra a napra a karnak már van kiemelt rendezvénye. (Mi a „kiemelt”? Nyitott kérdés a kommunikációs irodának.) | S | R1 | 6. modul |

## Most nem (won't have this time)

Teremfoglalás (a helyszín csak szöveg) · résztvevői regisztráció és jegyértékesítés · ismétlődő rendezvények · hírlevél (K-06) · a rendezvényleírás többnyelvűsége.

## Szabályok

- Egy tétel egy felhasználói történet, az INVEST-ismérvek szerint. Ami nem fér bele egy kiadásba, azt felbontjuk – a felhasználói út mentén, nem rétegek (adatbázis, API, felület) szerint.
- Üzleti szabályt (szám, határidő, jogosultság) a tétel nem talál ki: ami nem a termékgazdától jön, az nyitott kérdés, felelőssel.
- Egy tétel akkor kerülhet munkába, ha teljesíti az indíthatóság feltételeit (Definition of Ready, [definition-of-done.md](definition-of-done.md)).
- A tétel a GitHub-tárolóban jegy (issue, „Új funkció” sablon), a projekt táblája a [kanban-tabla.md](kanban-tabla.md) szerint követi.
- A backlog változását pull request rögzíti; a sorrendről a termékgazda dönt.

## Nyomon követés: tételből követelmény

A specifikációk elkészülte után a tételek követelményazonosítókra bomlanak. Ez a táblázat azt mutatja, hol él tovább egy tétel; az áthúzott sorok olyan döntést jelölnek, amelyet később a termékgazda megváltoztatott.

| Tétel | Követelmények |
|:--|:--|
| B-01 | SPEC 001: REQ-001…004 |
| B-02, B-03 | SPEC 001: REQ-010, REQ-011 |
| ~~B-04, B-05~~ | ~~SPEC 001: REQ-020…025~~ – a SPEC 003 (közös karbantartás) felváltotta: REQ-201…203, közzététel jóváhagyás nélkül |
| B-06, B-07, B-08 | SPEC 001: REQ-040…043; SPEC 003: REQ-206, REQ-210 |
| B-09 | SPEC 001: REQ-031; SPEC 003: REQ-208 |
| B-10 | SPEC 001: REQ-050; SPEC 002 |
| B-11 | SPEC 001: REQ-051 |
| B-12 | SPEC 001: REQ-027 |
| B-13 | SPEC 001: REQ-005 (K-04 nyitott) |
| B-14 | SPEC 002: REQ-090, REQ-091 |
| ~~B-15~~ | ~~SPEC 001: REQ-026~~ – jóváhagyás híján tárgytalan; helyette SPEC 003: REQ-211 (teendő-emlékeztető) |
| B-20 | SPEC 002: REQ-101…103 |
| B-21 | SPEC 002: REQ-110, REQ-111 |
| B-22 | SPEC 002: REQ-120…122 |
| B-30 | SPEC 005: REQ-401, REQ-402 |
| B-31 | SPEC 005: REQ-403 |
| B-32 | SPEC 005: REQ-404…407 |
| B-40 | SPEC 004: REQ-301…309 |
| (új) | SPEC 003: REQ-204, REQ-205 (témák, campusok), REQ-207 (háttérdokumentumok) – a változáskérésből érkezett tételek |
