# Üzemeltetési kézikönyv

A rendezvénynaptár élesítése és üzemeltetése (15. modul, SPEC 004, ADR-0008). A riasztások (`uzemeltetes/riasztasok.yml`) „teendo” címkéje ennek a dokumentumnak az R-szakaszaira mutat.

## Környezetek

| Környezet | Mire való | Adat | Ki telepít |
|:--|:--|:--|:--|
| fejlesztői | helyi munka (`make api`, `docker compose`) | mintaadat | a fejlesztő |
| előnézeti | pull requestenként, a változás kipróbálása | mintaadat, üres induló adatbázis | a platform, automatikusan |
| éles | a felhasználók | valódi adat | ember, a kiadás után (docs/kiadas.md) |

A három környezet ugyanazt a konténerképet futtatja; a különbség csak a környezeti változókban van. Az előnézeti környezet soha nem kap éles adatot, és nem küld valódi levelet (nincs `SMTP_GAZDA`, a munkás csak naplóz).

## Beállítások és titkok

| Változó | Éles érték | Honnan |
|:--|:--|:--|
| `ENV` | `eles` | blueprint |
| `AUTH_MODE` | `oidc` | blueprint |
| `DATABASE_URL` | a felügyelt adatbázis kapcsolati címe | a platform adja (`fromDatabase`) |
| `SECRET_KEY` | véletlen, legalább 256 bit | a platform képzi (`generateValue`) |
| `OIDC_KIADO`, `OIDC_KLIENS`, `OIDC_TITOK` | az egyetemi azonosítási szolgáltatótól | ember viszi fel a platform felületén |
| `METRIKA_TOKEN` | véletlen, legalább 32 karakter | a platform képzi |
| `SMTP_GAZDA`, `SMTP_PORT`, `SMTP_FELADO` | az egyetemi levelezőszerver | ember viszi fel |
| `NAPLO_FORMATUM` | `json` (élesben ez az alapértelmezés) | — |

Titok soha nem kerül a tárolóba, a konténerképbe vagy a naplóba. A titkokat a platform titoktára tárolja; a tárolóban csak a nevük szerepel. Titokcserekor (például kiszivárgás gyanújánál) a régi értéket azonnal érvénytelenítjük, és a cserét feljegyezzük.

## Telepítés

1. A kiadást ember hozza létre (docs/kiadas.md); a `kiadas.yml` a képeket a kiadás címkéjével feltölti.
2. A platformon az API és a munkás képét a kiadás címkéjére állítjuk.
3. A telepítés előtti lépés (`preDeployCommand: alembic upgrade head`) lefuttatja a migrációt. Ha elbukik, a telepítés leáll, a régi változat fut tovább.
4. Az új példány csak akkor kap forgalmat, ha a `/api/ready` 200-at ad (elérhető adatbázis, naprakész séma).
5. Telepítés után: `/api/ready`, a nyilvános naptár és egy bejelentkezés kézi ellenőrzése; a riasztások 30 percig figyelemmel.

**Visszaállítás.** Az előző címkéjű képet telepítjük újra. A migrációk bővítő jellegűek (docs/kiadas.md), ezért a régi kód az újabb sémán is fut. Adatbázis-visszaállításra csak adatvesztés vagy -sérülés esetén kerül sor (lásd alább).

## Mentés és visszaállítás

- A felügyelt adatbázis folyamatos mentést és időpontra visszaállítást (PITR) ad; a visszaállítási ablak a platform előfizetésétől függ.
- Ezen felül hetente logikai mentés (`pg_dump -Fc`) készül, amelyet a platformtól független helyen tárolunk. A megőrzési idő nyitott kérdés (K-17).
- **Visszaállítási próba** havonta és minden nagyobb migráció előtt: `uv run python scripts/visszaallitas_proba.py`. A szkript mentést készít, ideiglenes adatbázisba visszaállítja, összeveti a sorok számát és a séma változatát, és kiírja az időt. Az eredményt (dátum, idő, eltérés) ide, a próbanaplóba jegyezzük. A CI minden futáskor a tesztadatbázison is lefuttatja.
- Éles adatbázison a próbát ember futtatja. Az ágensnek nincs éles hozzáférése (alapelvek, 7. pont).

| Dátum | Környezet | Táblák / sorok | Eltérés | Idő | Ki |
|:--|:--|:--|:--|:--|:--|
| | | | | | |

## Riasztások és teendők

A riasztás akkor jó, ha emberi teendő tartozik hozzá. Minden szabályhoz itt van, mit kell tenni.

### R1 – Az API nem érhető el

1. A platform felületén: fut-e a szolgáltatás, mi volt az utolsó telepítés, sikerült-e?
2. `curl https://<cím>/api/health` és `/api/ready`: ha a health is hibás, a folyamat áll (napló: indítási hiba, például `KonfiguraciosHiba`); ha csak a ready, az adatbázis vagy a séma a gond (R2, illetve az utolsó migráció).
3. Ha az utolsó telepítés óta romlott el: visszaállítás az előző képre, a vizsgálat utána.

### R2 – Megugrott a hibaarány

1. A naplóban a `szint: ERROR` sorok útvonal (`utvonal`) szerint: egy végpont vagy minden?
2. Egy kérés teljes története a kérésazonosító (`keres`) szerint kereshető; a felhasználó a hibaüzenet mellett ezt is látja (`X-Request-ID`).
3. Ha minden végpont hibázik: adatbázis (kapcsolatok száma, tárhely), külső szolgáltatás (azonosítás). Ha telepítés után: visszaállítás.

### R3 – Lassú a nyilvános nézet

1. Az NFR-01 küszöbe 500 ms a 95. percentilisben. Nőtt-e a forgalom (`rn_keresek_total`), vagy csak a válaszidő?
2. Az adatbázis lassú lekérdezései (`pg_stat_statements`, ha elérhető); hiányzó index a szűrőfeltételekre (egység, téma, campus, időszak).
3. Átmenetileg: a példányszám növelése. A tartós megoldás pull requestben, teszttel.

### R4 – Akadozik az értesítések küldése

1. Fut-e a munkás? Ha nem, újraindítás; a sor magától kiürül, a kimenő sor miatt levél nem vész el (ADR-0005).
2. Ha fut: a munkás naplójában `küldés sikertelen` sorok – a hiba típusa (`hiba`) megmondja, hogy a levelezőszerver elérhetetlen, elutasít vagy hitelesítési gond van.
3. A végleg sikertelen értesítéseket (hat próbálkozás után) a levelezőszerver javítása után kézzel lehet újra sorba állítani: `UPDATE kimeno_ertesites SET probalkozas = 0, kovetkezo_probalkozas = now() WHERE elkuldve IS NULL;` – éles adatbázison ember futtatja, és feljegyzi.

## Incidens

**Incidens** minden olyan esemény, amely a felhasználók számára rontja a szolgáltatást vagy veszélyezteti az adatokat.

1. **Észlelés és bejelentés.** Aki észleli, a csapat csatornáján jelzi; egy ember átveszi az irányítást (incidensfelelős).
2. **Hatás csökkentése előbb, ok keresése utána.** Visszaállítás, a hibás funkció kikapcsolása, példányszám növelése.
3. **Személyes adat érintettsége.** Ha személyes adat sérülhetett (kiszivárgás, jogosulatlan hozzáférés, adatvesztés), az incidensfelelős azonnal értesíti az egyetem adatvédelmi tisztviselőjét. A felügyeleti hatóság felé a bejelentésről a GDPR 33. cikke szerint ő dönt; ennek határideje a tudomásszerzéstől számított 72 óra.
4. **Utólagos elemzés** a `docs/templates/incidens.md` sablonnal, a helyreállítás után, hibáztatás nélkül: a kérdés az, mi tette lehetővé a hibát, nem az, hogy ki hibázott.

## Az ágens szerepe az üzemeltetésben

| Az ágens… | Szabad? |
|:--|:--|
| kiexportált naplórészletet elemez, összefoglal, hipotézist javasol | igen |
| incidensjelentés vázlatát írja a sablonból | igen, ember átnézi |
| ütemezetten ellenőrzi a nyilvános végpontokat (`eles-ellenorzes.yml`) | igen, csak olvasva |
| javítást ír pull requestben, teszttel | igen, a szokásos kapukon át |
| éles adatbázishoz, titkokhoz, a platform telepítési jogához hozzáfér | nem |
| éles migrációt, visszaállítást, adatjavítást futtat | nem |

A naplórészletet átadás előtt ellenőrizzük: a napló személyes adatot nem tartalmaz (NFR-03), de egy hibaüzenet idézhet felhasználói bevitelt.
