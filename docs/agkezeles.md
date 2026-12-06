# Ágkezelés, commitok és pull requestek (6. modul)

A tároló a GitHub flow-t követi rövid életű ágakkal. A `main` ág mindig működő, kiadható állapotban van;
minden változás pull requesten, zöld CI-on és emberi jóváhagyáson át kerül rá. A szabály emberre és ágensre
egyaránt vonatkozik; a betartását nem a jó szándék, hanem a `main` ág védelme biztosítja.

## Ágak
- **`main`**: védett. Közvetlenül senki nem ír rá, kényszerített feltöltés és törlés nincs.
- **Munkaágak** a `main` ágból, rövid, beszédes névvel:
  - `feature/<azonosító>-<rövid-név>` – új funkció (például `feature/REQ-211-teendo-emlekezteto`)
  - `fix/<azonosító>-<rövid-név>` – hibajavítás (például `fix/REQ-101-ical-pontosvesszo`)
  - `docs/<rövid-név>`, `ci/<rövid-név>`, `chore/<rövid-név>` – egyéb munka
  - `modul-NN` – a tankönyv moduljainak összefoglaló ága (kivétel; a modul végén összefésülve)
- Egy ág egy változás. Életideje lehetőleg legfeljebb néhány nap; ha tovább nyúlik, kisebb részekre bontjuk.
- Összefésülés után az ágat töröljük.
- Párhuzamos ágensmunkához külön worktree (`claude --worktree <név>`); a `.claude/worktrees/` a `.gitignore`-ban van.

## Commitok
- **Egy commit egy logikai lépés**, működő állapottal (alapelvek, 3. pont). Nagy változást `git add -p`-vel bontunk.
- **Conventional Commits 1.0.0:** `<típus>(<hatókör>): <leírás>`
  - típusok: `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `ci`, `build`, `chore`
  - hatókör: a kódbázis egy része – `api`, `web`, `mobile`, `spec`, `arch`, `ci`, `env`, `hook`, `deps`, vagy egy
    backend-modul neve (`rendezvenyek`, `ertesites`, `push` …)
  - a leírás magyarul, felszólító vagy főnévi alakban, pont nélkül
- **Követelmény a láblécben:** `Refs: REQ-211` (több is lehet). A régebbi `feat(REQ-211): …` alak is elfogadott,
  de új commitban a láblécet használjuk.
- **Nem visszafelé kompatibilis változás** (szerződés, adatbázis, beállítás): `!` a típus után, és
  `BREAKING CHANGE: <mi változik, mit kell tenni>` lábléc.
- **MI-közreműködés:** az ágens commitjában `Co-Authored-By:` lábléc (a Claude Code alapbeállítása; ne kapcsold ki).

Példa:

```text
feat(ertesites): teendő-emlékeztető a határidő előtt három munkanappal

A munkás rendezvényenként egy levelet küld a felelősöknek; teendőnként és
határidőnként egyszer. A 0007-es migráció a régi emlékeztetőtáblát cseréli.

Refs: REQ-211, K-11
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```

## Pull request
- Leírás a `.github/pull_request_template.md` szerint – az ágens is ebből írja, a szakaszokat nem hagyja ki.
- Félkész munkához piszkozat (draft) pull request; átnézésre csak zöld CI-jal kérjük.
- Az átnéző a SPEC ellen nézi: megvalósult-e minden érintett követelmény, van-e hozzá teszt, gyengült-e meglévő
  teszt. A Claude-átnézés (`claude-atnezes.yml`) tájékoztató, nem helyettesíti az emberi jóváhagyást.
- Összefésülés **összefésülő committal** (nem squash, nem rebase), az üzenet: `Merge: <cím> (#<szám>)`.

## A `main` ág védelme (GitHub: Settings → Branches vagy Rules → Rulesets)
A tároló gazdája állítja be; az ágens nem.

| Szabály | Érték |
|---|---|
| összefésülés csak pull requesttel | igen |
| jóváhagyó átnézések száma | legalább 1 |
| új commit után a korábbi jóváhagyás érvényét veszti | igen |
| kötelező állapotellenőrzések | az Ellenőrzés munkafolyamat feladatai: Backend, Titokkeresés, Üzemeltetési leírások, Felület, Mobilalkalmazás, Végponttól végpontig, Konténerképek |
| az ág naprakész legyen a `main`-nel összefésülés előtt | igen |
| a beszélgetések lezárása összefésülés előtt | igen |
| kényszerített feltöltés | nem engedélyezett |
| az ág törlése | nem engedélyezett |
| kivétel rendszergazdáknak | nincs |

## Az ágens szabályai
1. A `main` ágra nem tölt fel, és nem fésül össze; pull requestet nyit.
2. Kényszerített feltöltést (`push --force`) nem használ, feltöltött commitot nem bázisol át, az előzményt nem írja át.
3. Commitonként egy logikai lépés, a fenti üzenetformával.
4. Ütközésnél leírja a két oldal szándékát, és jóváhagyásig nem oldja fel, ha a két oldal ugyanazt a követelményt
   eltérően érti. A migrációs láncot (`down_revision`) külön ellenőrzi.
5. Jóváhagyni, címkét vagy kiadást létrehozni nem tud és nem is kér rá jogot (docs/kiadas.md).
6. Visszaállításnál előbb néz (`git status`, `git log`, `git reflog`), mentő ágat készít, és `reset --hard`-ot csak
   kifejezett kérésre futtat.

A helyi tiltások (`.claude/settings.json`: `git push --force *`, `git push origin main`) a parancs szövegére
illeszkednek, ezért csak kiegészítik a kiszolgáló oldali védelmet, nem helyettesítik.

## Címkék
- `vX.Y.Z` – kiadás, szemantikus verzióval; ember hozza létre (docs/kiadas.md).
- `mNN-start`, `mNN-kesz` – a tankönyv moduljainak kiinduló és mintamegoldás-állapota; nem kiadások.

## Hibából vissza
- Feltöltött hibás commit: `git revert <commit>` új pull requestben. Összefésülő commitnál `-m 1`; utána az ág
  újbóli összefésülése nem hozza vissza a visszavont változást.
- Fel nem töltött munka: `git reset --soft` / `--mixed`, `git commit --amend`, `git stash`.
- Elveszett commit vagy ág: `git reflog`, majd `git branch mentes-<név> <kivonat>`.
- Titok a tárolóban: előbb a titok visszavonása és cseréje, utána értesítés a SECURITY.md szerint; az előzmény
  átírásáról a tároló gazdája dönt.
