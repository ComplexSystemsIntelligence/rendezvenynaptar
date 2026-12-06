# Rendezvénynaptár – mintaprojekt

A *Vibe coding és hatékony szoftverfejlesztés MI-ágensekkel* (Pannon Egyetem) nyílt tankönyv mintaprojektje: egyetemi rendezvénynaptár, amelyet több szervezeti egység több szerepkörű munkatársa szerkeszt, rendezvényenként rögzíti az igényeket, a felelősöket és a médiamegjelenést, és amelynek nyilvános része a honlapon és mobilon is megjelenik.

- Kézikönyv: <https://complexsystemsintelligence.github.io/vibe-coding/kezikonyv/>
- Gyakorlati útmutató: <https://complexsystemsintelligence.github.io/vibe-coding/gyakorlat/>
- A projekt leírása: [docs/mintaprojekt.md](docs/mintaprojekt.md)

## Indítás

Az ajánlott út a fejlesztői konténer: ebben minden eszköz a megfelelő változatban fut, a parancsok bashben.

1. Klónozd a tárolót, és nyisd meg a mappát a VS Code-ban.
2. Parancspaletta (Ctrl+Shift+P, macOS-en Cmd+Shift+P): **Dev Containers: Reopen in Container**. Az első építés több percig tart.
3. A konténer termináljában készítsd el a helyi beállítást, és töltsd ki (a `.env` nem kerül verziókezelésbe):

   ```bash
   cp .env.example .env
   ```

4. Indítsd el az adatbázist, és ellenőrizd:

   ```bash
   docker compose up -d
   docker compose ps      # a db szolgáltatás fut (healthy)
   ```

5. Indítsd el a Claude Code-ot a tároló gyökerében (`claude`). Az első indításkor hagyd jóvá a projekt MCP-szerverét (`.mcp.json`), ha megbízol benne.

Leállítás: `docker compose down`. A Claude Code munkarendjét (CLAUDE.md, skill, átnéző alágens, hookok) a [CLAUDE.md](CLAUDE.md) és a `.claude/` mappa írja le.

## Modulok és címkék

A tároló a könyv moduljaival együtt fejlődik. Minden gyakorlat kiinduló állapota az `mNN-start`, a mintamegoldás az `mNN-kesz` címke:

```bash
git switch -c sajat-munkam m06-start    # a 6. gyakorlat kiinduló állapota
git diff m06-start m06-kesz             # a mintamegoldás változtatásai
```

| Címke | Állapot |
|---|---|
| `m06-start` | projektleírás, alapelvek, sablonok, CLAUDE.md; még nincs specifikáció és kód |
| `m06-kesz` | SPEC 001 (rendezvények rögzítése, jóváhagyása és közzététele) mintamegoldása |

A további modulok (architektúra, backend, frontend, middleware, mobil, tesztelés, CI/CD, felhő) címkéi a könyv fejezeteivel együtt készülnek el.

## Licenc

MIT. A tankönyv szövege külön licenc (CC BY-NC-SA 4.0) alatt áll.
