# Történettérkép – a rendezvénynaptár kiadásai

A térkép a rendezvény útját követi a felvételtől a lezárásig (vízszintesen, balról jobbra), és a kiadások szerint szeleteli (függőlegesen, felülről lefelé). Egy oszlop egy felhasználói tevékenység, egy cella az ahhoz tartozó történetek a [backlogból](backlog.md). A térkép Jeff Patton módszerét követi: előbb a teljes út, utána a szeletek.

## A gerinc: a rendezvény útja

| 1 Felvétel | 2 Igények | 3 Döntés a közzétételről | 4 Megjelenés | 5 Követés máshol | 6 Változás és lezárás | 7 Hozzáférés |
|:--|:--|:--|:--|:--|:--|:--|
| a szervező rögzíti a rendezvényt | szervezési és médiaigények felelőssel, határidővel | beküldés, jóváhagyás vagy visszaküldés | nyilvános naptár, nyilvános API, láthatóság | naptárprogram, kari honlap, telefon | lemondás, értesítés, emlékeztető | bejelentkezés, szerepkörök |

## Szeletek

| Szelet | 1 Felvétel | 2 Igények | 3 Döntés | 4 Megjelenés | 5 Követés máshol | 6 Változás és lezárás | 7 Hozzáférés |
|:--|:--|:--|:--|:--|:--|:--|:--|
| **1. kiadás – a jóváhagyott rendezvény a nyilvános naptárban** | B-01 rögzítés kötelező adatokkal | B-02 szervezési igény · B-03 médiaigény | B-04 beküldés · B-05 jóváhagyás, visszaküldés | B-06 nyilvános naptár · B-07 nyilvános API · B-08 belső láthatóság · B-09 médiafeladatlista | – | B-12 lemondás | B-11 szerepkörök kiosztása · fejlesztői azonosítás |
| **2. kiadás – kapcsolódás a külvilághoz** | – | – | B-14 értesítés e-mailben | – | B-20 iCal-előfizetés · B-21 beágyazható naptár · B-22 MI-ágens lekérdezése | B-15 emlékeztető a jóváhagyóknak | B-10 egyetemi bejelentkezés |
| **3. kiadás – mobilon** | – | – | – | – | B-30 telepíthető webalkalmazás · B-31 mobilalkalmazás · B-32 push értesítés követett rendezvényről | – | – |
| **Nyilvános indulás előtt** | – | – | – | – | – | – | B-40 éles üzem: állapot, napló, metrika, mentés |
| **Később, ha kell** | B-13 figyelmeztetés kiemelt rendezvények ütközésére | – | – | – | – | – | – |
| **Most nem** | ismétlődő rendezvények · többnyelvű leírás | teremfoglalás · résztvevői regisztráció, jegy | – | – | hírlevél (K-06) | – | – |

## A legvékonyabb szelet

Az 1. kiadás első, végigfutó változata egyetlen rendezvény útja a gerinc mentén: a szervező rögzít egy nyilvános rendezvényt egy fotósigénnyel (B-01, B-03), beküldi (B-04), a jóváhagyó jóváhagyja (B-05), a rendezvény megjelenik a nyilvános naptárban és API-ban (B-06, B-07), a fotósigény pedig a kommunikációs feladatlistán (B-09). Ez a szelet már bemutatható a termékgazdának; a többi történet ezt vastagítja.

## Hogyan használjuk

- Új történet először a térképre kerül: melyik tevékenységhez tartozik, melyik szeletbe. Ha egyikhez sem, az hatókörkérdés, és a termékgazda dönt róla.
- A szeletek sorrendje a termékgazdáé; a szeleten belüli sorrendet a backlog adja.
- A térkép a projekttel együtt változik: ha egy döntés átrendezi a gerincet (például megszűnik a jóváhagyás), a térkép és a backlog ugyanabban a pull requestben módosul.
