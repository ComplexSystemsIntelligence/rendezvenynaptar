# MI-fejlesztési szabályzat

Állapot: **mintamegoldás – tervezet** · Felülvizsgálat: félévente és minden nagyobb eszközváltozáskor · Módosítás: pull requestben, a csapat jóváhagyásával

Ez a szabályzat azt rögzíti, hogyan dolgozunk MI-ágensekkel a rendezvénynaptáron és a szervezet többi fejlesztésében: mit szabad, mit kell, mit tilos, és ki felel érte. Minden szabály mellett ott áll, mi kényszeríti ki. Ahol „csak megállapodás” szerepel, ott a betartás rajtunk múlik.

## 1. Hatály

Minden szoftverfejlesztésre vonatkozik, amelyben MI-ágens vagy MI-asszisztens közreműködik: a munkatársakra, a külsős közreműködőkre és a szervezet kódján dolgozó hallgatókra is. A projekt saját szabályai (CLAUDE.md, docs/alapelvek.md) ezt kiegészítik, nem írják felül.

## 2. Eszközök és fiókok

- MI-eszközt munkára csak a szervezet fiókjával, üzleti feltételek mellett használunk. Magáncélú előfizetés a szervezet kódjához és adataihoz nem használható. — *managed beállítás: `forceLoginMethod`, `forceLoginOrgUUID`*
- Az engedélyezett modellek listáját a szervezeti beállítás rögzíti. — *`availableModels`*
- Ha valaki olyan eszközt szeretne, amely nincs a listán, szóljon a konfigurációgazdának; nem kerülő úton próbálja ki. — *csak megállapodás*

## 3. Adatok

| Adat | Kerülhet a munkamenetbe? | Feltétel |
|:--|:--|:--|
| nyilvános (nyílt forráskód, közzétett dokumentáció) | igen | – |
| belső forráskód és dokumentáció | igen | szervezeti fiók |
| bizalmas (nem publikált kutatási eredmény, partner kódja) | korlátozottan | a partner hozzájárulása; szükség esetén nulla adatmegőrzés |
| személyes adat (résztvevők, munkatársak, hallgatók) | csak mintaadatként vagy anonimizálva | éles adat nem; kétség esetén az adatvédelmi tisztviselő |
| titok (jelszó, kulcs, token) | nem | ha mégis bekerült: azonnali csere és bejelentés |

A munkamenet mindaz, amit az ágens lát: a beolvasott fájl, a parancs kimenete, a beillesztett szöveg. — *managed és projektbeállítás: `permissions.deny` a `.env`-fájlokra és a `secrets/` mappára; fejlesztéshez `app/mintaadatok.py`*

A helyi munkamenet-átiratokat 14 napig őrizzük meg. — *`cleanupPeriodDays: 14`*

## 4. Munkamód

- A változás kockázati osztálya (R0, R1, R2) a SPEC-ben áll, és az dönti el, mely jóváhagyás kötelező. — *SPEC-sablon (docs/templates/SPEC.md)*
- A jóváhagyási pontok és felelőseik az 5. pont szerint. A fő ágra csak zöld CI-vel és emberi jóváhagyással kerülhet kód. — *ágvédelem, `.github/workflows/ellenorzes.yml`*
- A jóváhagyott tesztet az ágens nem gyengítheti. — *`.claude/hooks/tesztvedelem.py`*
- Az ágens nem fér hozzá éles adathoz, titokhoz és telepítési joghoz (alapelvek, 7. pont). Kiadást és telepítést ember végez. — *docs/kiadas.md, docs/uzemeltetes.md*
- A jóváhagyásokat megkerülő engedélyezési mód nem kapcsolható be. — *`permissions.disableBypassPermissionsMode: "disable"`*

## 5. Szerepek és jóváhagyás (RACI)

| Döntés | Fejlesztő | Vezető fejlesztő | Termékgazda | Átnéző | Biztonsági felelős |
|:--|:--:|:--:|:--:|:--:|:--:|
| J1 – SPEC jóváhagyása | C | C | A/R | I | C (R2-nél A is) |
| J2 – terv és ADR | R | A | C | I | C (R2-nél A is) |
| J3 – lépés commitja | A/R | I | – | – | – |
| J4 – átnézés és beolvasztás a fő ágba | R | C | – | A | C (R2-nél A is) |
| J5 – kiadás | I | A/R | I | – | C |

R: végrehajtja · A: jóváhagyja, felel érte · C: konzultál · I: tájékoztatják. A szervezeti beállításokért a konfigurációgazda (R) és a biztonsági felelős (A), a költségkeretért a fejlesztési vezető felel.

## 6. Felelősség és jelölés

- A commit szerzője felel minden sorért, akár ő írta, akár az ágens. Ha nem tudja elmagyarázni, nem commitolja. — *átnézés, szóbeli kérdés*
- Az MI-közreműködést a pull request jelöli: mely részeket készítette ágens, és ki nézte át. — *`.github/pull_request_template.md`, „MI-közreműködés” szakasz; commitban a Claude Code alapértelmezett társszerzői sora*

## 7. Külső kapcsolatok

- MCP-szerver csak az engedélyezett listáról. — *`allowManagedMcpServersOnly`, `allowedMcpServers`*
- Plugin csak engedélyezett piactérről. — *`strictKnownMarketplaces`*
- Új függőség csak átnézéssel, licencellenőrzéssel. — *CI, Dependabot*
- Egy munkamenet ne kapjon egyszerre hozzáférést privát adathoz, nem megbízható tartalomhoz és külső kommunikációhoz. — *csak megállapodás; MCP-lista*

## 8. Incidens

Azonnal szólj a vezető fejlesztőnek, ha titok vagy személyes adat került egy munkamenetbe, ha az ágens váratlanul viselkedett (például a feladaton kívüli fájlhoz nyúlt), vagy ha biztonsági hibát találtál. Titoknál az első lépés a csere. Ha személyes adat érintett, az adatvédelmi tisztviselőt is értesíteni kell; a hatósági bejelentésről ő dönt. Az elemzés a docs/templates/incidens.md sablonnal készül, hibáztatás nélkül.

## 9. MI-funkció a fejlesztett alkalmazásban

Ha egy alkalmazásba MI-funkció kerülne (csevegő, generált szöveg közzététele, értékelés), az csak az adatvédelmi tisztviselő és a jogi terület bevonásával kerülhet specifikációba: ilyenkor a szervezet az MI-rendelet szerint szolgáltatóvá válhat, átláthatósági kötelezettségek terhelhetik, oktatási vagy foglalkoztatási célnál pedig nagy kockázatú besorolás is felmerülhet.

## 10. Képzés és felülvizsgálat

- Hozzáférést az kap, aki elvégezte a rövid bevezető képzést: az eszköz működése és korlátai, az adatbesorolás, a jóváhagyási pontok, az incidens bejelentése. A részvételt dokumentáljuk (MI-rendelet, 4. cikk). — *csak megállapodás*
- Félévente átnézzük a szabályzatot a mérési terv (docs/meresi-terv.md) eredményei, az incidensek és az eszközváltozások alapján.

## Melléklet: a szervezeti beállítások tervezete

Linuxon és a fejlesztői konténerben: `/etc/claude-code/managed-settings.json`. Ellenőrzés: `/status`, a „Setting sources” sorban „Enterprise managed settings (file)”.

```json
{
  "forceLoginMethod": "claudeai",
  "forceLoginOrgUUID": "<a szervezet azonosítója>",
  "availableModels": ["sonnet", "opus", "haiku"],
  "permissions": {
    "deny": ["Read(./.env)", "Read(./.env.*)", "Read(./secrets/**)"],
    "disableBypassPermissionsMode": "disable"
  },
  "allowManagedMcpServersOnly": true,
  "allowedMcpServers": [{ "serverName": "rendezvenynaptar" }],
  "strictKnownMarketplaces": [
    { "source": "github", "repo": "ComplexSystemsIntelligence/vibe-coding" }
  ],
  "cleanupPeriodDays": 14,
  "claudeMd": "Éles személyes adatot és titkot ne kérj, és ne olvass be. Minden változáshoz SPEC- vagy jegyhivatkozás kell."
}
```

A kulcsokat bevezetés előtt a Claude Code beállítási referenciájának aktuális változatával egyeztetjük (https://code.claude.com/docs/en/settings-reference).
