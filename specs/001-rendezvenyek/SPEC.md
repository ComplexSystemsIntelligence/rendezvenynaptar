# SPEC 001: Rendezvények rögzítése, jóváhagyása és közzététele

Állapot: **mintamegoldás – tervezet (J1-re vár)** · **Részben felváltotta: SPEC 003 (2026-12-05)** · Módosítva: 2026-12-05 (K-03 döntés, REQ-006, REQ-043 típusszűrés) · Jóváhagyta: –
Kockázati osztály: **R2** (szerepkörök és jogosultságok, személyes adat) · Kapcsolódó jegy: –

> Ez a fájl a tankönyv 7. gyakorlatának mintamegoldása. A számok és határidők egy része
> javaslat; ezek a Nyitott kérdések között, felelőssel szerepelnek. Saját projektben a
> termékgazda dönt róluk.

## 1. Cél és üzleti indoklás

Az egyetem szervezeti egységeinek rendezvényei ma e-mailekben, táblázatokban és a honlapszerkesztők
postafiókjában szóródnak szét. Ütközések, késve érkező média- és szervezési igények, elavult honlapi
adatok a következmények. A cél, hogy a rendezvények **egy helyen, jóváhagyva és időben** jelenjenek
meg a honlapon és mobilon, a média- és szervezési igények pedig a rendezvénnyel együtt, felelőssel és
határidővel érkezzenek.

Mérhető cél (javaslat, K-01): az első félév végére a nyilvános rendezvények legalább 90%-a a
rendszeren keresztül jelenik meg a honlapon.

## 2. Hatókör

- rendezvény rögzítése, szerkesztése, beküldése, jóváhagyása, visszaküldése, lemondása;
- szervezési igények (helyszín, technika, ellátás, egyéb) felelőssel és határidővel;
- médiaigények (fotós, videós, sajtóközlemény, közösségi média) és befogadásuk;
- láthatóság: nyilvános, egyetemi belső, egységen belüli;
- nyilvános naptár (lista és havi nézet) és nyilvános, csak olvasható API a honlap és a mobil számára;
- értesítések e-mailben a munkafolyamat eseményeiről.

## 3. Nem cél (ebben a körben)

- teremfoglalás (a rendszer csak szövegesen rögzíti a helyszínt);
- résztvevői regisztráció, jegyértékesítés;
- ismétlődő rendezvények;
- hírlevél-integráció (K-06);
- a rendezvényleírás többnyelvűsége (a felület magyar és angol, a leírás egynyelvű);
- push értesítés és iCal-előfizetés (a 10–12. modul önálló specifikációja).

## 4. Szereplők és forgatókönyvek

| Szerepkör | Jogosultság röviden |
|---|---|
| Látogató | a nyilvános, jóváhagyott rendezvények megtekintése |
| Munkatárs | a nyilvános és az egyetemi belső rendezvények megtekintése bejelentkezés után |
| Szervező | rendezvény létrehozása és szerkesztése a saját egységében; beküldés; lemondás |
| Jóváhagyó | a saját egysége beküldött rendezvényeinek jóváhagyása vagy visszaküldése |
| Kommunikációs munkatárs | minden médiaigény megtekintése, befogadása és lezárása |
| Egységgazda | a saját egység szerepköreinek kiosztása |

Egy felhasználó több egységben és több szerepkörben is lehet.

**Fő forgatókönyv.** A szervező piszkozatot hoz létre, megadja az adatokat, a szervezési és médiaigényeket,
majd beküldi. A jóváhagyó jóváhagyja vagy indoklással visszaküldi. A jóváhagyott nyilvános rendezvény
megjelenik a nyilvános naptárban és API-ban; a médiaigények a kommunikációs munkatársak feladatai közé
kerülnek.

**Állapotok:** piszkozat → beküldött → jóváhagyott; beküldött → visszaküldött → (szerkesztés) → beküldött;
bármely állapotból → lemondott.

## 5. Funkcionális követelmények (EARS, MoSCoW)

### Rögzítés
- REQ-001 [M] A rendszer minden rendezvényhez rögzíti a címet, a kezdés és a befejezés időpontját, a helyszínt, a szervező szervezeti egységet, a láthatóságot és legalább egy felelőst.
- REQ-002 [M] Ha a szervező kötelező adat nélkül próbálja menteni a rendezvényt, akkor a rendszer nem menti, és megnevezi a hiányzó mezőket.
- REQ-003 [M] Ha a befejezés időpontja nem későbbi a kezdésnél, akkor a rendszer nem menti a rendezvényt, és jelzi a hibát.
- REQ-004 [M] A rendszer az időpontokat egyértelmű időzónával tárolja, és Europe/Budapest zónában jeleníti meg.
- REQ-006 [X] ~~A rendszer minden rendezvényhez rögzíti a rendezvény típusát egy karbantartott típuslistából. (A lista: K-10)~~ (Felváltotta: SPEC 003, ADR-0006)
- REQ-005 [S] Amikor a szervező menti a rendezvényt, és ugyanazon a napon ugyanannak a karnak van másik jóváhagyott, „kiemelt” jelölésű rendezvénye, a rendszer figyelmeztet, de a mentést nem akadályozza meg.

### Igények
- REQ-010 [M] A rendszer rendezvényenként tetszőleges számú szervezési igényt rögzít típussal, leírással, felelőssel és határidővel.
- REQ-011 [M] A rendszer rendezvényenként médiaigényt rögzít a fotós, videós, sajtóközlemény és közösségi média típusok közül, leírással és kívánt határidővel.

### Munkafolyamat
- REQ-020 [X] ~~Amikor a szervező beküldi a piszkozatot, a rendszer „beküldött” állapotba teszi.~~ (Felváltotta: SPEC 003, ADR-0006)
- REQ-021 [X] ~~Amikor egy rendezvény „beküldött” állapotba kerül, a rendszer e-mail-értesítést küld a szervező egység minden jóváhagyójának.~~ (Felváltotta: SPEC 003, ADR-0006)
- REQ-022 [X] ~~Amíg a rendezvény „beküldött” állapotú, a rendszer a szervezőnek csak a megjegyzés módosítását és a beküldés visszavonását engedi.~~ (Felváltotta: SPEC 003, ADR-0006)
- REQ-023 [X] ~~Amikor a jóváhagyó jóváhagyja a rendezvényt, a rendszer „jóváhagyott” állapotba teszi, és rögzíti a jóváhagyó azonosítóját és az időpontot.~~ (Felváltotta: SPEC 003, ADR-0006)
- REQ-024 [X] ~~Ha a jóváhagyó visszaküldi a rendezvényt, akkor a rendszer kötelezően bekéri az indoklást, „visszaküldött” állapotba teszi a rendezvényt, és értesíti a szervezőt.~~ (Felváltotta: SPEC 003, ADR-0006)
- REQ-025 [X] ~~A rendszer csak a rendezvény szervező egységéhez rendelt jóváhagyónak engedi a jóváhagyást és a visszaküldést.~~ (Felváltotta: SPEC 003, ADR-0006)
- REQ-026 [X] ~~Ha egy beküldött rendezvényről 3 munkanapon belül nem születik döntés, akkor a rendszer emlékeztetőt küld a jóváhagyóknak és az egységgazdának. (K-03 eldöntve: 3 munkanap)~~ (Felváltotta: SPEC 003, ADR-0006)
- REQ-027 [M] Amikor a szervező vagy a jóváhagyó lemond egy rendezvényt, a rendszer „lemondott” állapotba teszi, megjelöli a nyilvános felületen, és értesíti a médiaigények kezelőit.
- REQ-028 [X] ~~Amikor egy jóváhagyott rendezvény időpontja vagy helyszíne megváltozik, a rendszer a változást a K-05 döntés szerint kezeli. (K-05)~~ (Felváltotta: SPEC 003, ADR-0006)

### Média
- REQ-030 [X] ~~Amikor egy médiaigényt tartalmazó rendezvény „jóváhagyott” állapotba kerül, a rendszer felveszi a médiaigényeket a kommunikációs munkatársak feladatai közé.~~ (Módosította: SPEC 003 REQ-208)
- REQ-031 [M] A rendszer a kommunikációs munkatársnak lehetővé teszi a médiaigény befogadását, elutasítását indoklással és lezárását.

### Közzététel
- REQ-040 [M] Amikor egy nyilvános láthatóságú rendezvény „jóváhagyott” állapotba kerül, a rendszer megjeleníti a nyilvános naptárban.
- REQ-041 [M] Amikor egy nyilvános láthatóságú rendezvény „jóváhagyott” állapotba kerül, a rendszer elérhetővé teszi a nyilvános API-ban.
- REQ-042 [M] A rendszer az egyetemi belső rendezvényeket csak bejelentkezett munkatársaknak, az egységen belülieket csak az egység tagjainak jeleníti meg.
- REQ-043 [M] A rendszer a nyilvános naptárban lista- és havi nézetet kínál, szervezeti egység és rendezvénytípus szerinti szűréssel.

### Jogosultság
- REQ-050 [M] A rendszer a felhasználókat az egyetemi egyszeri bejelentkezéssel (OpenID Connect) azonosítja.
- REQ-051 [M] A rendszer az egységgazdának lehetővé teszi a saját egysége szerepköreinek kiosztását és visszavonását.

## 6. Elfogadási kritériumok (Given–When–Then)

- AC-001a (REQ-001, REQ-002) Adott egy új rendezvény felelős nélkül; amikor a szervező menti; akkor a rendszer nem menti, és a hiányzó felelőst jelzi.
- AC-003a (REQ-003) Adott egy rendezvény, amelynek befejezése megegyezik a kezdéssel; amikor a szervező menti; akkor a rendszer hibát jelez.
- AC-004a (REQ-004) Adott egy 2027. március 28-i, 10:00-kor kezdődő rendezvény (a téli–nyári időszámítás váltásának napja); amikor a nyilvános API visszaadja; akkor a kezdés időzónával együtt helyes.
- AC-005a (REQ-005) Adott a kar egy jóváhagyott kiemelt rendezvénye május 10-én; amikor ugyanerre a napra egy másik kiemelt rendezvényt mentenek; akkor figyelmeztetés jelenik meg, és a mentés megtörténik.
- AC-010a (REQ-010) Adott egy piszkozat; amikor a szervező két szervezési igényt ad hozzá felelőssel és határidővel; akkor mindkettő megjelenik a rendezvény adatlapján.
- AC-011a (REQ-011) Adott egy piszkozat; amikor a szervező fotós- és sajtóközlemény-igényt rögzít; akkor mindkettő elmentődik típussal és határidővel.
- AC-020a (REQ-020, REQ-021) Adott egy teljes piszkozat; amikor a szervező beküldi; akkor az állapot „beküldött”, és az egység minden jóváhagyója e-mailt kap.
- AC-022a (REQ-022) Adott egy beküldött rendezvény; amikor a szervező módosítja az időpontot; akkor a rendszer elutasítja a módosítást.
- AC-023a (REQ-023) Adott egy beküldött rendezvény; amikor a jóváhagyó jóváhagyja; akkor az állapot „jóváhagyott”, és a jóváhagyó és az időpont rögzített.
- AC-024a (REQ-024) Adott egy beküldött rendezvény; amikor a jóváhagyó indoklás nélkül próbálja visszaküldeni; akkor a rendszer kéri az indoklást.
- AC-025a (REQ-025) Adott egy másik egység jóváhagyója; amikor jóvá próbálja hagyni a rendezvényt; akkor a rendszer 403-as hibával elutasítja.
- AC-026a (REQ-026) Adott egy N+1 munkanapja beküldött rendezvény döntés nélkül; amikor lefut az emlékeztető feladat; akkor a jóváhagyók és az egységgazda emlékeztetőt kapnak.
- AC-027a (REQ-027) Adott egy jóváhagyott rendezvény fotósigénnyel; amikor a szervező lemondja; akkor a nyilvános naptárban „elmarad” jelöléssel szerepel, és a kommunikációs munkatárs értesítést kap.
- AC-030a (REQ-030) Adott egy beküldött rendezvény fotósigénnyel; amikor jóváhagyják; akkor az igény megjelenik a kommunikációs feladatlistán.
- AC-031a (REQ-031) Adott egy befogadott médiaigény; amikor a kommunikációs munkatárs lezárja; akkor az igény lezárt állapotú.
- AC-040a (REQ-040, REQ-041) Adott egy beküldött nyilvános rendezvény; amikor jóváhagyják; akkor megjelenik a nyilvános naptárban és a `/api/public/events` válaszában.
- AC-042a (REQ-042) Adott egy jóváhagyott egyetemi belső rendezvény; amikor egy bejelentkezés nélküli látogató lekéri a naptárat; akkor a rendezvény nem jelenik meg.
- AC-043a (REQ-043) Adott három kar jóváhagyott rendezvényei; amikor a látogató egy karra szűr; akkor csak annak rendezvényei jelennek meg.
- AC-050a (REQ-050) Adott egy bejelentkezés nélküli felhasználó; amikor a szervezői felületet nyitja meg; akkor a rendszer az egyetemi bejelentkezésre irányítja.
- AC-051a (REQ-051) Adott egy egységgazda; amikor egy munkatársnak jóváhagyói szerepkört ad; akkor a munkatárs jóváhagyhatja az egység rendezvényeit.

## 7. Nem funkcionális követelmények

- NFR-01 Teljesítmény: a nyilvános havi nézet 2000 rendezvény mellett a 95. percentilisben 500 ms alatt töltődik be (javaslat, K-02).
- NFR-02 Hozzáférhetőség: a nyilvános felület megfelel a WCAG 2.2 AA szintnek; az automatikus ellenőrzés (axe) nem jelez súlyos hibát.
- NFR-03 Adatvédelem: a felelősök neve és e-mail-címe a nyilvános felületen és a nyilvános API-ban nem jelenik meg; naplóba személyes adat nem kerül.
- NFR-04 Biztonság: minden módosító végpont ellenőrzi a szerepkört és a szervezeti egységet; a nyilvános API csak olvasható, és sebességkorlátozott.
- NFR-05 Nyomon követhetőség: a rendszer minden állapotváltozást rögzít (ki, mikor, miből mibe), és ezt az érintett egység jóváhagyói megtekinthetik.

## 8. Érintett komponensek és interfészek

Új rendszer; a részletes terv a PLAN.md dolga (8. modul). Ismert interfészek: egyetemi OpenID Connect-azonosítás;
e-mail-küldés (SMTP vagy szolgáltatás); nyilvános REST API a honlapnak és a mobilnak (`/api/public/events`).

## 9. Nyitott kérdések

- K-01 Mi a bevezetés mérhető célja, és ki méri? — felelős: termékgazda
- K-02 Elfogadható-e az NFR-01 küszöbe, és mekkora a várható rendezvényszám? — felelős: termékgazda, üzemeltetés
- ~~K-03 Hány munkanap után menjen emlékeztető (REQ-026)?~~ **Eldöntve (2026-12-05, dr. Abonyi János): 3 munkanap.** Nyitva marad: K-03b Számítanak-e az ünnepnapok munkanapnak? — felelős: a jóváhagyók képviselője
- K-04 Mely rendezvények számítanak „kiemeltnek” (REQ-005), és ki jelöli? — felelős: kommunikációs iroda
- K-05 Jóváhagyás utáni időpont- vagy helyszínmódosításnál kell-e újra jóváhagyni (REQ-028)? — felelős: kommunikációs iroda
- K-06 Kell-e a jóváhagyott rendezvényeket hírlevélbe küldeni? Ha igen, külön specifikáció. — felelős: kommunikációs iroda
- K-10 Mely rendezvénytípusok legyenek a listában (például előadás, konferencia, nyílt nap), és ki tartja karban? — felelős: kommunikációs iroda
- K-07 Mennyi ideig őrizzük meg a lemondott és a lezajlott rendezvények adatait? — felelős: adatvédelmi tisztviselő

## 10. Végponttól végpontig ellenőrzés

1. `make e2e` (a 10. modultól): a szervező felvesz egy nyilvános rendezvényt fotósigénnyel, beküldi;
   a jóváhagyó jóváhagyja; a rendezvény megjelenik a nyilvános naptárban és a `/api/public/events` válaszában;
   a fotósigény megjelenik a kommunikációs feladatlistán.
2. Ugyanez egyetemi belső rendezvénnyel: a bejelentkezés nélküli nézetben és a nyilvános API-ban nem jelenik meg.
3. `make test-api`: minden REQ-azonosítóhoz legalább egy zöld teszt (a PR követelmény–teszt táblázata szerint).
