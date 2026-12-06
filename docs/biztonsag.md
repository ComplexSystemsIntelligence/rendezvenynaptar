# Biztonsági áttekintés

A rendezvénynaptár biztonsági kontrolljai (13. modul, SPEC 006, ADR-0010). Új funkció előtt és nagyobb változásnál ez a dokumentáció a kiindulópont; a `/security-review` és a Claude-átnézés ehhez méri a változást.

## Fenyegetésmodell röviden

| Összetevő | Mit védünk | Fő fenyegetés | Kontroll |
|:--|:--|:--|:--|
| Nyilvános API, iCal, widget | rendelkezésre állás; a nem nyilvános rendezvények | túlterhelés; nem nyilvános adat kiszivárgása | sebességkorlát (NFR-04); a nyilvános lekérdezés csak közzétett, nyilvános rendezvényt ad, felelős és e-mail nélkül (NFR-03) |
| Bejelentkezett API | rendezvények, dokumentumok, médiaigények | jogosulatlan hozzáférés, munkamenet-lopás | OIDC (ADR-0003); HttpOnly, Secure, SameSite süti; minden végponthoz 401-teszt |
| Háttérdokumentumok | a feltöltött fájlok | kártékony fájl, útvonal-manipuláció, nagy fájl | típus- és méretellenőrzés (REQ-207); a tárolt név a szerveré, nem a feltöltőé; letöltés csak bejelentkezve |
| Webes felület | a felhasználó böngészője | XSS, kattintáseltérítés | React szövegként jelenít meg; CSP `unsafe-inline` nélkül; `frame-ancestors 'none'` (REQ-501) |
| Push és mobil | eszközazonosító (token) | visszaélés a nyilvános végponttal | tokenformátum, tokenenkénti korlát, sebességkorlát; lejárt feliratkozás törlése (SPEC 005) |
| MCP-szerver | a kliensoldali MI-ágens | promptinjektálás a rendezvények szövegében | csak olvas; utasításaiban jelzi, hogy a szabad szöveg adat (REQ-504) |
| Tároló és CI | forráskód, titkok, kiadások | titok a tárolóban; kártékony függőség; jogosulatlan írás a munkafolyamatból | titokvédelmi hook és gitleaks (REQ-502); legszűkebb `permissions`; nincs `pull_request_target`; Dependabot, heti függőségvizsgálat, SBOM (REQ-505) |
| Éles gép | adatbázis, mentések | elérhető adatbázis, titok a gépen | az adatbázis nem nyit portot; titok a `.env.eles` fájlban, `chmod 600`; az ágensnek nincs hozzáférése (ADR-0008) |

## OWASP Top 10:2025 – hol tart a rendezvénynaptár

| Kategória | Kontroll a rendezvénynaptárban |
|:--|:--|
| A01 Hozzáférés-szabályozás hibái | a backend minden végponton ellenőriz (a felületen elrejtett gomb nem jogosultság); 401-tesztek; a nyilvános lekérdezés szűrése tesztelt |
| A02 Hibás biztonsági beállítás | élesben a fejlesztői bejelentkezés indulni sem tud (ADR-0003); biztonsági fejlécek; `server_tokens off` |
| A03 Szoftver-ellátásilánc hibái | zárolt függőségek; Dependabot; heti audit; SBOM; csomagnév ellenőrzése felvétel előtt |
| A04 Kriptográfiai hibák | TLS a Caddyn; jelszót nem tárolunk (OIDC); a munkamenet kulcsa véletlen |
| A05 Injektálás | SQLAlchemy paraméterezett lekérdezések; a felület szövegként jelenít meg; az iCal mezői escape-elve (Hypothesis-teszt) |
| A06 Nem biztonságos tervezés | SPEC, ADR, fenyegetésmodell; kockázati osztály minden SPEC-ben |
| A07 Hitelesítési hibák | egyetemi SSO (OIDC, PKCE); nincs saját jelszókezelés |
| A08 Szoftver- vagy adatintegritási hibák | a CI rögzített akcióváltozatokkal; a kiadást ember hozza létre; a képeket a CI építi |
| A09 Biztonsági naplózás és riasztás hibái | strukturált napló kérésazonosítóval, személyes adat nélkül; riasztási szabályok (15. modul) |
| A10 Kivételes helyzetek hibás kezelése | RFC 9457 hibaválaszok belső részletek nélkül; a készenléti végpont hibánál sem ad ki kapcsolati adatot |

## MI-specifikus kockázatok és szabályok

- **Promptinjektálás.** Minden szöveg, amelyet az ágens olvas – issue, pull request, napló, rendezvényleírás, weboldal –, tartalmazhat utasításnak álcázott szöveget. Az ágens ezeket adatként kezeli; éles jogosultsága nincs; a Claude-átnézés csak olvas és megjegyzést ír.
- **Nem létező vagy megtévesztő csomagnév.** Új függőséget csak úgy veszünk fel, hogy a nevét a csomagregiszterben ellenőriztük (gazda, letöltésszám, tároló), és a pull request leírása megindokolja.
- **Skillek, pluginok, MCP-szerverek.** Csak ismert forrásból, átnézés után; a projekt `.mcp.json`-ja verziókezelt, és csak a saját, csak olvasó szerverünket tartalmazza.
- **Titkok.** Az ágens a `.env` fájlokat nem olvassa (`permissions.deny`) és nem írja (titokvédelmi hook).

## Ellenőrzések áttekintése

| Mikor | Mi fut | Kapu? |
|:--|:--|:--|
| az ágens minden fájlírásakor | tesztvédelem, titokvédelem (PreToolUse) | rákérdez, illetve megtagad |
| az ágens munkája végén | `make gyors`: ruff, mypy, adatbázis nélküli tesztek (Stop-hook) | igen |
| minden pull requesten | CI: tesztek, lefedettség, mypy, gitleaks, CodeQL, végponttól végpontig, képek, fejlécek | igen |
| minden pull requesten | Claude-átnézés, emberi átnézés; szükség szerint `/security-review` | ember dönt |
| hetente | függőségvizsgálat, CodeQL a teljes kódon, mutációs tesztelés | nem; issue lesz belőle |
| kiadáskor | SBOM a képekhez | nem |

## Az ágens munkakörnyezete és a mélységi védelem

- **Külső határ.** Az ágens a fejlesztői konténerben dolgozik (`.devcontainer/`); ez a munkamenet határa: a fájleszközök, az MCP-szerverek és a hookok is ezen belül futnak. A jóváhagyások teljes kikapcsolása csak ezen a határon belül megengedett.
- **Beépített sandbox.** Aki konténer nélkül, a saját gépén (macOS, Linux, WSL2) dolgozik, kapcsolja be a Claude Code sandboxát (`/sandbox`), és a hitelesítő mappákat (például `~/.ssh`) tiltsa olvasásra. A konténeren belül nem használjuk: ott csak gyengített üzemmódban indulna, és a Docker-parancsokat ki kellene venni alóla.
- **Hálózati engedélylista.** Csak a munkához szükséges, szűk tartományok; tág, közös tartomány (például `github.com`) nem kerül rá.

| Réteg | Kontroll a rendezvénynaptárban |
|:--|:--|
| Fiók és hozzáférés | egyetemi SSO; a tároló írási joga csak a csapatnak; ágvédelem |
| Adat | `.env` olvasása tiltva; mintaadat kitalált szereplőkkel; személyes adat nem kerül a munkamenetbe |
| Eszköz és konnektor | a projekt `.mcp.json`-ja csak a saját, csak olvasó szervert tartalmazza; a plugin a könyv tárolójából |
| Ágens | engedélyező és tiltó szabályok (`.claude/settings.json`); tesztvédelmi, titokvédelmi, jóváhagyási és „kész” hook; fejlesztői konténer |
| Ellenőrzés | átnézés friss kontextussal és emberrel; `/security-review`; CI: tesztek, mypy, CodeQL, gitleaks, fejlécek |
| Napló és audit | git-előzmény és pull requestek; CI-napló; strukturált alkalmazásnapló (15. modul) |
