# Kanban-tábla

A rendezvénynaptár munkája egy GitHub-projekt táblanézetén (board) látszik. A tábla nem ütemez, hanem láthatóvá teszi, hol tart egy tétel, és hol torlódik a munka. A szabályok kiinduló javaslatok; a csapat a visszatekintéseken módosítja őket, pull requestben.

## Mezők

| Mező | Típus | Értékek |
|:--|:--|:--|
| Állapot (Status) | egyszeres választás – a tábla oszlopai | Ötlet · Specifikálandó · Indítható · Folyamatban · Átnézés · Kész |
| Prioritás | egyszeres választás | M · S · C · W |
| Kockázat | egyszeres választás | R0 · R1 · R2 |
| Kiadás | egyszeres választás | 1 · 2 · 3 · indulás előtt · később |

Egy kártya egy jegy (issue) vagy egy pull request. A jegyet az „Új funkció” sablon szerint nyitjuk; a backlogtétel azonosítója (B-…) a jegy címében szerepel.

## Oszlopok és szabályok

| Oszlop | Korlát | Mi van itt? | Kilépés feltétele |
|:--|:-:|:--|:--|
| **Ötlet** | – | a backlog tételei, prioritás szerint | a termékgazda kiválasztja a következő tételt |
| **Specifikálandó** | 2 | interjú, SPEC.md vagy – kis tételnél – elfogadási kritériumok a jegyben | teljesül az indíthatóság (Definition of Ready); R1–R2-nél a SPEC jóváhagyva (J1) |
| **Indítható** | 3 | jóváhagyott, indítható tételek | valaki elvállalja, és ágat nyit: `feature/<azonosító>-<rövid-név>` |
| **Folyamatban** | 2 | terv (PLAN.md, J2), kis lépések, tesztek, commitok REQ-hivatkozással | pull request nyitva, kitöltött sablonnal |
| **Átnézés** | 2 | független ágens-átnézés a SPEC ellen és emberi átnézés | emberi jóváhagyás (J4) és zöld ellenőrzés, összefésülés |
| **Kész** | – | összefésült, a Definition of Done szerint kész tételek | a kiadásban szerepel (J5) |

## Miért ott van a korlát, ahol van

Az ágenssel a kód gyorsan elkészül, az átnézés viszont emberi idő. Ha a Folyamatban oszlop korlátlan, a munka az Átnézés előtt torlódik: sok félkész ág, egyre nagyobb eltérés a fő ágtól, egyre nehezebb összefésülés. Ezért a Folyamatban korlátja nem a fejlesztők vagy az ágensek számához, hanem az átnézési kapacitáshoz igazodik. Ha az Átnézés oszlop megtelt, új munka nem indul: aki felszabadul, átnéz.

A GitHub-projekt oszlopkorlátja csak jelzés: a túllépést kiemeli, de nem akadályozza meg. A korlát betartása csapatszabály, amelyet a napi egyeztetésen nézünk meg.

## Automatizmusok

- A projekt beépített munkafolyamatai: lezárt jegy és összefésült pull request automatikusan a Kész oszlopba kerül.
- A tárolóból nyitott, „funkció” címkéjű jegyek automatikusan bekerülnek a projektbe, Ötlet állapotban.
- Az állapotot ember állítja; ágens csak javasolhat (például: „a B-06 pull requestje zöld, átnézésre vár”).

## Párhuzamos ágensmunka

Egy fejlesztő egyszerre legfeljebb két tételen dolgozik, mindegyiket külön munkapéldányban (git worktree), külön ágens-munkamenettel. A két tétel ne érintse ugyanazokat a fájlokat; ha mégis, az egyiket előbb fésüljük össze.

## Amit a tábla mutat

- **Átfutási idő:** az Indítható oszlopból a Kész oszlopig eltelt idő tételenként.
- **Torlódás:** melyik oszlop van tartósan a korlátján.
- **Visszalépések:** hányszor került vissza kártya az Átnézésből a Folyamatba, és miért – a visszatekintés anyaga.

Ezeket a csapat együtt nézi meg, és nem egyéni teljesítmény mérésére használja.
