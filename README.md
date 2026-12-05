# Rendezvénynaptár – mintaprojekt

[![Ellenőrzés](https://github.com/ComplexSystemsIntelligence/rendezvenynaptar/actions/workflows/ellenorzes.yml/badge.svg)](https://github.com/ComplexSystemsIntelligence/rendezvenynaptar/actions/workflows/ellenorzes.yml)

A *Vibe coding és hatékony szoftverfejlesztés MI-ágensekkel* (Pannon Egyetem) nyílt tankönyv mintaprojektje: egyetemi rendezvénynaptár, amelyet több szervezeti egység több szerepkörű munkatársa szerkeszt, rendezvényenként rögzíti az igényeket, a felelősöket és a médiamegjelenést, és amelynek nyilvános része a honlapon és mobilon is megjelenik.

- Kézikönyv: <https://complexsystemsintelligence.github.io/vibe-coding/kezikonyv/>
- Gyakorlati útmutató: <https://complexsystemsintelligence.github.io/vibe-coding/gyakorlat/>
- A projekt leírása: [docs/mintaprojekt.md](docs/mintaprojekt.md)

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
