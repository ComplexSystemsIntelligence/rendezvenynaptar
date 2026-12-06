# A mintaprojekt: rendezvénynaptár

A könyv minden modulja ugyanazt az alkalmazást fejleszti tovább. Ez a függelék a kiinduló elképzelést, a technológiai alapokat és a modulonkénti fejlődését írja le. A részletes követelményeket nem itt rögzítjük: azok a kézikönyv 7. fejezetében, interjúval születnek meg, és a mintaprojekt tárolójában, verziókezelve élnek.

## A kiinduló elképzelés

Egy egyetem több szervezeti egysége rendszeresen szervez rendezvényt. A cél egy közös rendezvénynaptár, amely

- **közös szerkesztést** tesz lehetővé: több szervezeti egység több szerepkörű munkatársa dolgozik benne, és mindenki csak a saját jogosultsága szerinti rendezvényeket látja és módosítja;
- **rendezvényenként rögzíti, mi kell hozzá:** helyszín, technika, ellátás, szervezési feladatok, és mindegyikhez felelős és határidő;
- **kezeli a médiamegjelenést:** a szervező fotós-, videós-, sajtóközlemény- és közösségimédia-igényt rögzíthet, amelyet a kommunikációs munkatársak fogadnak be;
- **jóváhagyási menettel indult**: az első változatban (SPEC 001) a rendezvény csak az arra jogosult jóváhagyó döntése után vált nyilvánossá; a termékgazda változáskérésére a SPEC 003 (`specs/003-kozos-karbantartas`) ezt közös karbantartásra cserélte – ez a projekt egyik tanulságos fordulata;
- **megjelenik a honlapon és mobilon:** beágyazható naptár, nyilvános API, iCal-előfizetés, progresszív webalkalmazás és egyszerű natív alkalmazás.

## Szerepkörök

| Szerepkör | Fő feladat |
|:--|:--|
| Látogató | a nyilvános naptár böngészése honlapon és mobilon, feliratkozás |
| Munkatárs | az egyetemi belső rendezvények megtekintése bejelentkezés után |
| Szervező | rendezvény rögzítése, igények és felelősök megadása, beküldés jóváhagyásra |
| Jóváhagyó | a saját egysége rendezvényeinek jóváhagyása vagy visszaküldése |
| Kommunikációs munkatárs | a médiaigények befogadása, ütemezése és lezárása |
| Egységgazda | a szervezeti egység szerepköreinek és beállításainak kezelése |
| Rendszergazda | szervezeti egységek, integrációk és rendszerbeállítások |

## Technológiai alapok

| Réteg | Választás | Indoklás röviden |
|:--|:--|:--|
| Backend | Python 3.12+, FastAPI, SQLAlchemy 2, Alembic | kutatói közegben ismerős nyelv; típusos, automatikus OpenAPI |
| Adatbázis | PostgreSQL | tranzakciók, egyidejűség, felhőben felügyelt szolgáltatásként is elérhető |
| Frontend | React, TypeScript, Vite, TanStack Query | elterjedt, jól tesztelhető; típusos kliens az OpenAPI-ból |
| Mobil | PWA, majd React Native és Expo | a webes kód és típusok újrahasznosítása |
| Hitelesítés | OpenID Connect (egyetemi SSO), fejlesztéshez helyi azonosító | szabványos, szerepkörök a saját adatbázisban |
| Tesztelés | pytest, Vitest, Testing Library, Playwright | mindhárom tesztszint lefedése |
| Szállítás | Docker, GitHub Actions, PaaS (pl. Render, Fly.io, Azure Container Apps) | ingyenes szinten is kipróbálható, egyszerű élesítés |

A választásokat a kézikönyv 8. fejezetének architekturális döntésnaplói (ADR) indokolják részletesen; a döntések ott, a csapat és a feladat ismeretében, felülvizsgálhatók.

## A projekt fejlődése modulonként

| Modul | Címke | Amit a mintaprojekt kap |
|:--|:--|:--|
| 3. Környezet | `m03-kesz` | indító tároló, dev container, CLAUDE.md, jogosultsági beállítások |
| 4. Módszertanok | `m05-kesz` | történettérkép, backlog, Kanban-tábla, Definition of Done |
| 5. Git | `m06-kesz` | ágkezelési szabály, PR- és issue-sablonok, védett fő ág |
| 6. Specifikáció | `m07-kesz` | SPEC 001: rendezvények rögzítése, jóváhagyása és közzététele |
| 7. Architektúra | `m08-kesz` | C4-diagramok, OpenAPI-szerződés, ER-modell, ADR-ek, PLAN.md |
| 8. Backend | `m09-kesz` | API, adatbázis, migrációk, szerepkörök, jóváhagyási menet |
| 9. Frontend | `m10-kesz` | nyilvános naptár, rendezvény-űrlap, jóváhagyói nézet |
| 10. Middleware | `m11-kesz` | értesítések, emlékeztetők, iCal, beágyazható widget, MCP-szerver |
| 11. Mobil | `m12-kesz` | PWA és Expo-alkalmazás push értesítéssel |
| 12–13. Minőség | `m14-kesz` | tesztkészlet, minőségi kapuk, biztonsági átnézés |
| 14–15. Szállítás | `m16-kesz` | CI/CD, konténerek, élesítés PaaS-en, megfigyelhetőség |
| 16–17. Csapat | `m18-kesz` | saját skillek és plugin, szabályzat, mérési terv |

## A tároló szerkezete

```text
rendezvenynaptar/
├── CLAUDE.md                 projektszabályok (rövid)
├── .claude/settings.json     jogosultságok, hookok
├── docs/
│   ├── alapelvek.md          nem alku tárgyát képező döntések
│   ├── architektura.md       C4-diagramok, rétegek
│   ├── adr/                  architekturális döntésnapló
│   └── templates/            SPEC, PLAN, TASKS, ADR sablon
├── specs/001-rendezvenyek/   SPEC.md, PLAN.md, TASKS.md
├── api/                      FastAPI backend
├── web/                      React + TypeScript frontend
├── mobile/                   Expo-alkalmazás
└── .github/workflows/        CI/CD
```
