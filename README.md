# Rendezvénynaptár – mintaprojekt

[![Ellenőrzés](https://github.com/ComplexSystemsIntelligence/rendezvenynaptar/actions/workflows/ellenorzes.yml/badge.svg)](https://github.com/ComplexSystemsIntelligence/rendezvenynaptar/actions/workflows/ellenorzes.yml)

*A vibe codingtól az ágensalapú szoftverfejlesztésig* (Pannon Egyetem) nyílt tankönyv mintaprojektje: egyetemi rendezvénynaptár, amelyet több szervezeti egység több szerepkörű munkatársa szerkeszt, rendezvényenként rögzíti az igényeket, a felelősöket és a médiamegjelenést, és amelynek nyilvános része a honlapon és mobilon is megjelenik.

- Kézikönyv: <https://complexsystemsintelligence.github.io/vibe-coding/kezikonyv/>
- Gyakorlati útmutató: <https://complexsystemsintelligence.github.io/vibe-coding/gyakorlat/> – a gép előkészítését lépésenként a 0. gyakorlat írja le
- A projekt leírása: [docs/mintaprojekt.md](docs/mintaprojekt.md)

## Indítás

A program öt részből áll: PostgreSQL-adatbázis (5432), levélfogó (Mailpit, 8025), API (FastAPI, 8000), háttérfolyamat a levelekhez és emlékeztetőkhöz (munkás), valamint a webes felület (Vite, 5173). Két úton indítható.

### Ajánlott: fejlesztői konténer (Windows, macOS, Linux)

Kell hozzá: Git, Visual Studio Code a *Dev Containers* bővítménnyel és Docker Desktop (Windows-on WSL 2-vel). Minden más – Python 3.12, uv, Node.js 22, pnpm, GitHub CLI, Claude Code – a konténerben van.

1. Klónozd a tárolót, és nyisd meg a mappát VS Code-ban. Windows-on a WSL fájlrendszerébe klónozz (például `\\wsl$\Ubuntu\home\<név>\`), mert így a konténer jóval gyorsabb.
2. Parancspaletta: **Dev Containers: Reopen in Container**. Az első építés néhány percig tart. Az adatbázis és a levélfogó a konténerrel együtt indul; a konténerből a `localhost:5432` az adatbázis, a `localhost:8025` a levélfogó.
3. A konténer termináljában (bash):

   ```bash
   make api-telepites     # Python-függőségek (uv)
   make migracio          # adatbázisséma
   make mintaadatok       # tesztfelhasználók és rendezvények (csak üres adatbázisba)
   make api               # API: http://localhost:8000/docs – ez a terminál foglalt marad
   ```

4. Második terminálban (VS Code: **Terminal → New Terminal**):

   ```bash
   make web-telepites     # felületi függőségek (pnpm)
   make web               # felület: http://localhost:5173
   ```

5. Tesztek: `make test-api` és `make test-web`. Claude Code: `claude` a konténer termináljában, vagy a Claude-panel.

A portokat a VS Code továbbítja a gépedre (Portok panel). Leállítás: a futó parancsokat Ctrl+C-vel, a konténert a VS Code bezárásával (a Compose-szolgáltatások is leállnak).

### Helyi telepítés (haladóknak)

Kell hozzá: Python 3.12 és [uv](https://docs.astral.sh/uv/), Node.js 22 és pnpm (`corepack enable`), GNU make, Docker. Windows-on WSL 2-ben dolgozz.

```bash
cp .env.example .env   # Windows PowerShell: Copy-Item .env.example .env
make db                # PostgreSQL és levélfogó Dockerben
make api-telepites && make migracio && make mintaadatok
make api               # külön terminálban: make web-telepites && make web
```

Leállítás: `docker compose down` (az adatok a `pgdata` kötetben megmaradnak; `docker compose down -v` törli őket).

Az összes parancs leírását a [Makefile](Makefile) tartalmazza, a hibaelhárítást a gyakorlati útmutató „Ha elakadsz” függeléke.

## Gyakorlatok és címkék

A tároló a könyv gyakorlataival együtt fejlődik. Minden gyakorlat kiinduló állapota az `mNN-start`, a mintamegoldás az `mNN-kesz` címke:

```bash
git switch -c sajat-munkam m09-start    # a 9. gyakorlat kiinduló állapota
git diff m09-start m09-kesz             # a mintamegoldás változtatásai
```

| Címke | Állapot |
|---|---|
| `m02-start`, `m02-kesz` | a csapat promptkönyvtára (docs/promptkonyvtar.md) |
| `m03-start`, `m03-kesz` | fejlesztői konténer, PostgreSQL (Compose), közös Claude Code-beállítások |
| `m04-start`, `m04-kesz` | a projekt munkarendje: CLAUDE.md, szabályfájl, commit-uzenet skill, átnéző alágens, hookok, MCP |
| `m05-start`, `m05-kesz` | történettérkép, backlog, Kanban-tábla, Definition of Done |
| `m06-start`, `m06-kesz` | ágkezelési szabályok, PR- és hibajegy-sablon |
| `m07-start`, `m07-kesz` | indító tároló → SPEC 001: rendezvények rögzítése, jóváhagyása és közzététele |
| `m08-start`, `m08-kesz` | architektúra (C4), ADR-0001…0004, OpenAPI-szerződés, PLAN és TASKS |
| `m09-start`, `m09-kesz` | backend a SPEC 001-hez: API, adatbázis, szerepkörök |
| `m10-start`, `m10-kesz` | webes felület |
| `m11-start`, `m11-kesz` | integrációk (SPEC 002): értesítés, iCal, widget, MCP-szerver |
| `m11-dontesek` | a SPEC 002 nyitott kérdéseinek döntései |
| `m11-kozos-karbantartas` | SPEC 003: közös karbantartás (ADR-0006) |
| `m12-start`, `m12-kesz` | mobil (SPEC 005): telepíthető webalkalmazás, Expo-alkalmazás, push |
| `m13-start`, `m13-kesz` | tesztelés ágenssel: tesztkészlet, tesztvédelem |
| `m14-start`, `m14-kesz` | kódminőség és biztonság (SPEC 006) |
| `m15-start`, `m15-kesz` | CI/CD: munkafolyamatok, konténerképek |
| `m16-start`, `m16-kesz` | élesítés és üzemeltetés (SPEC 004) |
| `m16-dontesek` | a SPEC 004 nyitott kérdéseinek döntései (éles telepítés virtuális gépen, mentés) |
| `m17-start`, `m17-kesz` | csapatszintű munkarend: a spec-ellenorzes skill, a biztonsagi-atnezo alágens, útvonalhoz kötött szabály, jóváhagyási hook tesztekkel, kódgazdák |
| `m18-start`, `m18-kesz` | MI-használati szabályzat, mérési terv, RACI |

A fő ág (`main`) a legfrissebb, teljes állapot; a 0. gyakorlat ezzel dolgozik.

## Licenc

MIT. A tankönyv szövege külön licenc (CC BY-NC-SA 4.0) alatt áll.
