# Az ágens konfigurációja: hatókörök és gazdák

A csapat közös ágensbeállításai a tárolóban élnek; a személyes beállítások (`~/.claude/`, `.claude/settings.local.json`) senki munkájának nem lehetnek feltételei. A `.claude/` mappa és a `CLAUDE.md` módosítása pull requesten át, a `CODEOWNERS` szerinti gazda jóváhagyásával kerül a fő ágra.

| Elem | Hely | Hatókör | Jellege | Gazda | Ki módosíthatja |
|:--|:--|:--|:--|:--|:--|
| projektútmutató | `CLAUDE.md` | projekt | kérés | gazdák | bárki, átnézéssel |
| mobilszabály | `.claude/rules/mobil.md` | projekt | kérés (útvonalhoz kötve) | gazdák | bárki, átnézéssel |
| engedély- és tiltólista | `.claude/settings.json` (`permissions`) | projekt | kikényszerítés | biztonsági gazda | csak a gazda jóváhagyásával |
| tesztvédelem, titokvédelem, jóváhagyás | `.claude/hooks/*.py` | projekt | kikényszerítés | biztonsági gazda | csak a gazda jóváhagyásával, teszttel |
| „kész” hook | `.claude/hooks/kesz.py` | projekt | kikényszerítés | gazdák | bárki, átnézéssel, teszttel |
| spec-ellenorzes skill | `.claude/skills/spec-ellenorzes/` | projekt | kérés | gazdák | bárki, átnézéssel és méréssel |
| biztonsagi-atnezo alágens | `.claude/agents/biztonsagi-atnezo.md` | projekt | kérés (csak olvasó eszközkör) | biztonsági gazda | csak a gazda jóváhagyásával |
| fejlesztői készlet | `enabledPlugins`, `extraKnownMarketplaces` | plugin | kérés | gazdák | a plugin tárolójában, kiadással |
| tájékoztató átnézés | `.github/workflows/claude-atnezes.yml` | projekt (CI) | felügyelet nélküli futás | gazdák | bárki, átnézéssel |

## Szabályok
- Új kikényszerítés (hook, tiltó szabály) csak akkor kerül be, ha jel indokolja, és van automatikus tesztje.
- Skill módosítása előtt és után mérés: a skillel és nélküle, friss munkamenetekben.
- A csapat ütemezett ágensfeladata a CI-ben fut, nem egy ember fiókjában.
