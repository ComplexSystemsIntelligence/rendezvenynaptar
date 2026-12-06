# SPEC 003 (változáskérés): Közös karbantartás, témák és helyszínek, háttérdokumentumok

Állapot: **mintamegoldás – jóváhagyva (J1)** · Jóváhagyta: dr. Abonyi János, 2026-12-05
Kockázati osztály: **R2** (jogosultsági modell változása, fájlfeltöltés) · Kapcsolódó: SPEC 001, SPEC 002, ADR-0006

## 1. A változás oka
A termékgazda döntése (2026-12-05): a rendezvénynaptárat **közösen tartják karban**. Bármely munkatárs
felvehet rendezvényt, rendelkezhet a közzétételéről, kérhet sajtót és médiát, és feltölthet háttérdokumentumot;
a nyilvános megjelenés előtt **nincs jóváhagyás**. A rendezvények az egyetemi honlap kategóriáihoz igazodnak:
témák és helyszínek (campusok) tetszőleges kombinációban.

## 2. Felváltott követelmények
- SPEC 001 REQ-020…025 (beküldés, jóváhagyás, visszaküldés, jóváhagyói jogosultság) – **megszűnik**, helyette REQ-203.
- SPEC 001 REQ-022, REQ-028 (módosítás beküldött/jóváhagyott állapotban) – **megszűnik**, helyette REQ-202.
- SPEC 001 REQ-006 (egyetlen rendezvénytípus) – **megszűnik**, helyette REQ-204, REQ-205.
- SPEC 001 REQ-030 (médiaigény a jóváhagyás után kerül a feladatlistára) – **módosul**: REQ-208.
- SPEC 001 REQ-026 (emlékeztető a jóváhagyóknak) – jóváhagyás híján **tárgytalan**; helyette REQ-211 (K-11 döntése).
- A *jóváhagyó* szerepkör megszűnik; a *szervező* szerepkör nem feltétele a szerkesztésnek.

## 3. Követelmények (EARS, MoSCoW)
- REQ-201 [M] A rendszer bármely bejelentkezett munkatársnak lehetővé teszi rendezvény létrehozását bármely szervezeti egység nevében.
- REQ-202 [M] A rendszer bármely bejelentkezett munkatársnak lehetővé teszi a számára látható rendezvény módosítását; minden módosítást naplóz (ki, mikor, mely mezők).
- REQ-203 [M] Amikor egy munkatárs közzéteszi a rendezvényt, a rendszer jóváhagyás nélkül „közzétett” állapotba teszi; a közzététel visszavonható, a rendezvény lemondható.
- REQ-204 [M] A rendszer minden rendezvényhez rögzíti a témáit (Egyetemi élet, Fenntarthatóság, Kultúra, Tudomány, Sport) tetszőleges kombinációban, legalább eggyel.
- REQ-205 [M] A rendszer minden rendezvényhez rögzíti a helyszínét adó campusokat (Veszprém, Ajka, Nagykanizsa, Zalaegerszeg) tetszőleges kombinációban, legalább eggyel.
- REQ-206 [M] A nyilvános naptár, a nyilvános API, az iCal, a beágyazott naptár és az MCP-szerver szűrhető szervezeti egységre, témára és campusra; több érték esetén bármelyik egyezése elég.
- REQ-207 [M] A rendszer bármely bejelentkezett munkatársnak lehetővé teszi háttérdokumentum feltöltését és törlését (PDF, Word, Excel, PowerPoint, kép; legfeljebb 20 MB); a dokumentumokat csak bejelentkezett munkatársak látják, a nyilvános felületen nem jelennek meg.
- REQ-208 [M] Amikor egy munkatárs médiaigényt (fotó, videó, sajtóközlemény, közösségi média) rögzít, az azonnal a kommunikációs feladatlistára kerül, a rendezvény állapotától függetlenül (lemondott kivételével).
- REQ-210 [M] A rendszer minden bejelentkezett munkatársnak megjeleníti és szerkeszthetővé teszi az összes rendezvényt, láthatóságtól függetlenül; a láthatóság csak a nyilvános felületekre vonatkozik (K-13 döntése).
- REQ-211 [M] Amikor egy rendezvény teendőjének (szervezési igényének) határideje legfeljebb 3 munkanapon belül van, a rendszer egyszer emlékeztetőt küld a rendezvény felelőseinek, rendezvényenként egy levélben; ha a határidő változik, az újra esedékes. Lemondott rendezvény teendőiről nem küld emlékeztetőt (K-11).
- REQ-209 [M] A rendszer a munkanapokat a Munka Törvénykönyve 102. § szerinti munkaszüneti napok és az évenkénti munkarend-rendelet áthelyezései szerint számolja (K-03b).

## 4. Elfogadási kritériumok
- AC-201a (REQ-201) Adott egy szerepkör nélküli munkatárs; amikor rendezvényt hoz létre egy tetszőleges egység nevében; akkor a rendezvény létrejön.
- AC-202a (REQ-202) Adott egy más által létrehozott, közzétett rendezvény; amikor egy munkatárs módosítja a helyszínét; akkor a módosítás megtörténik, és a naplóban szerepel a módosító és a „helyszin” mező.
- AC-203a (REQ-203) Adott egy piszkozat; amikor a munkatárs közzéteszi; akkor azonnal megjelenik a nyilvános API-ban, jóváhagyás nélkül.
- AC-204a (REQ-204) Adott egy rendezvény téma nélkül; amikor mentik; akkor a rendszer a hiányzó témát jelzi.
- AC-206a (REQ-206) Adott egy Kultúra+Sport és egy Tudomány témájú rendezvény; amikor a látogató Sportra szűr; akkor csak az első jelenik meg.
- AC-207a (REQ-207) Adott egy feltöltött háttérdokumentum; amikor a nyilvános API-t vagy bejelentkezés nélkül a letöltési címet kérik; akkor a dokumentum nem érhető el.
- AC-207b (REQ-207) Adott egy 20 MB-nál nagyobb vagy nem engedélyezett típusú fájl; amikor feltöltik; akkor a rendszer elutasítja és megnevezi az okot.
- AC-208a (REQ-208) Adott egy piszkozat; amikor fotósigényt rögzítenek; akkor az igény megjelenik a kommunikációs feladatlistán.
- AC-210a (REQ-210) Adott egy egységen belüli rendezvény; amikor egy másik egység szerepkör nélküli munkatársa módosítja és közzéteszi; akkor mindkettő sikerül, a nyilvános API-ban mégsem jelenik meg.
- AC-211a (REQ-211) Adott egy rendezvény 2027. május 3-i (hétfő) határidejű teendővel; amikor a munkás 2027. április 28-án (szerda) fut; akkor a rendezvény felelősei egy levelet kapnak a teendőről, a május 20-i határidejűről nem.
- AC-209a (REQ-209) 2026. december 23. (szerda) után az első munkanap december 28. (hétfő), mert december 24–26. munkaszüneti nap.

## 5. Lezárt feltételezések
- Veszprém külön campus, bár a honlap kategóriái között nem szerepelt — a termékgazda megerősítette (2026-12-05).
- K-13 lezárva (2026-12-05, termékgazda): „Mindenki mindent szerkeszthet” — az egységen belüli rendezvényt is (REQ-210).
- K-14 lezárva (2026-12-05, termékgazda): az „egyetemi” és az „egységen belüli” láthatóság is marad.
- K-11 lezárva (2026-12-06, termékgazda): „A rendezvényekkel kapcsolatos teendőkhöz vannak emlékeztetők.” → REQ-211.
- Feltételezés (a termékgazda felülbírálhatja, beállításból módosítható): az emlékeztető a határidő előtt 3 munkanappal megy (a K-03-ban rögzített szám), és a rendezvény felelőseinek szól, mert a teendőnél csak a felelős neve ismert, az e-mail-címe nem.

## 6. Nyitott kérdések
- ~~K-11~~ lezárva (2026-12-06): teendő-emlékeztetők (REQ-211).
- K-12 A 2027. évi munkarend-rendelet megjelenésekor az áthelyezett napokat fel kell venni (`api/app/munkanap.py`). — felelős: üzemeltetés
- ~~K-14~~ lezárva (2026-12-05, termékgazda): mindkét láthatóság marad. Viselkedésük ma azonos (bejelentkezve látható, nyilvánosan nem); a különbség a szándékot jelöli, és egy későbbi funkció (például egyetemi hírlevél) építhet rá.
