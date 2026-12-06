# Üzemeltetési kézikönyv

A rendezvénynaptár élesítése és üzemeltetése (16. modul, SPEC 004, ADR-0008). A rendszer egy virtuális gépen, Docker Compose-zal fut (K-15). Nem üzemkritikus (K-16): nincs ügyelet és vállalt szolgáltatási szint, a hibákat munkaidőben kezeljük. A riasztási szabályok (`uzemeltetes/riasztasok.yml`) „teendo” címkéje ennek a dokumentumnak az R-szakaszaira mutat; ugyanezek a teendők érvényesek, ha a hibát a napi ellenőrzés vagy egy felhasználó jelzi.

## Környezetek

| Környezet | Mire való | Adat | Ki telepít |
|:--|:--|:--|:--|
| fejlesztői | helyi munka (`make api`, `docker compose --profile teljes`) | mintaadat | a fejlesztő |
| éles | a felhasználók, egy virtuális gépen (`compose.eles.yaml`) | valódi adat | ember, a kiadás után (docs/kiadas.md) |

Mindkét környezet ugyanazokat a konténerképeket futtatja; a különbség csak a beállításokban van.

## Beállítások és titkok

A gépen a `.env.eles` fájl tartalmazza őket (minta: `.env.eles.example`). A fájl nem kerül a tárolóba, csak a gép gazdája és az üzemeltető olvashatja (`chmod 600`).

| Változó | Tartalom |
|:--|:--|
| `RN_VALTOZAT` | a telepített kiadás címkéje, például `v0.5.0` |
| `RN_TARTOMANY` | a tartománynév; a Caddy erre kér TLS-tanúsítványt |
| `POSTGRES_JELSZO`, `SECRET_KEY` | hosszú, véletlen érték (`openssl rand -base64 32`) |
| `OIDC_KIADO`, `OIDC_KLIENS`, `OIDC_TITOK` | az egyetemi azonosítási szolgáltatótól |
| `SMTP_GAZDA`, `SMTP_PORT` | az egyetemi levelezőszerver |
| `METRIKA_TOKEN` | üresen hagyva a metrikavégpont nem létezik |

Titok soha nem kerül a tárolóba, a konténerképbe vagy a naplóba. Titokcserekor (például kiszivárgás gyanújánál) a régi értéket azonnal érvénytelenítjük, és a cserét feljegyezzük.

## A gép előkészítése

1. Docker és Docker Compose telepítése; a tűzfalon csak a 80-as és a 443-as port nyitott (SSH a gép gazdájának szabályai szerint).
2. A tartománynév a gép címére mutat (a Caddy csak így kap tanúsítványt).
3. A tároló klónozása, a `.env.eles` kitöltése, majd az első telepítés (lent).
4. A `mentesek/` mappa gépen kívüli másolása (például éjszakai `rsync` egy egyetemi tárhelyre) – a gép gazdájával egyeztetve.

## Telepítés

```bash
# a kiadás címkéje: RN_VALTOZAT a .env.eles-ben
docker compose -f compose.eles.yaml --env-file .env.eles pull
docker compose -f compose.eles.yaml --env-file .env.eles run --rm api alembic upgrade head
docker compose -f compose.eles.yaml --env-file .env.eles up -d
```

1. A kiadást ember hozza létre (docs/kiadas.md); a `kiadas.yml` a képeket a kiadás címkéjével feltölti.
2. A migráció külön, egyszer fut, a régi változat futása mellett. Ha elbukik, nem indítjuk az új változatot.
3. Telepítés után: `curl https://<tartomány>/api/ready` (200, a séma az új migráció), a nyilvános naptár és egy bejelentkezés kézi ellenőrzése.

**Visszaállítás.** Az előző kiadás címkéjét írjuk vissza, majd `pull` és `up -d`. A migrációk bővítő jellegűek (docs/kiadas.md), ezért a régi kód az újabb sémán is fut. Adatbázis-visszaállításra csak adatvesztés vagy -sérülés esetén kerül sor (lásd alább).

## Mentés és visszaállítás

- A `mentes` szolgáltatás naponta logikai mentést készít (`pg_dump -Fc`) a `mentesek/` mappába, dátummal ellátott fájlnévvel. Mentést nem törlünk (K-17); a lemezhelyet figyelni kell.
- A mentések személyes adatot is tartalmaznak, az adatbázisból már törölt adatot is. A megőrzés adatvédelmi vonatkozását a K-18 rögzíti.
- **Visszaállítás egy mentésből:** a mentést egy új adatbázisba állítjuk vissza, ellenőrizzük, majd az alkalmazást átállítjuk rá. Egy éles adatbázis felülírása előtt mindig friss mentés készül.
- **Visszaállítási próba** havonta és minden nagyobb migráció előtt: `uv run python scripts/visszaallitas_proba.py`. A szkript mentést készít, ideiglenes adatbázisba visszaállítja, összeveti a sorok számát és a séma változatát, és kiírja az időt. Az eredményt ide, a próbanaplóba jegyezzük. A CI minden futáskor a tesztadatbázison is lefuttatja.
- Éles adatbázison a próbát ember futtatja. Az ágensnek nincs éles hozzáférése (alapelvek, 7. pont).

| Dátum | Környezet | Táblák / sorok | Eltérés | Idő | Ki |
|:--|:--|:--|:--|:--|:--|
| | | | | | |

## Riasztások és teendők

A riasztás akkor jó, ha emberi teendő tartozik hozzá. Minden szabályhoz itt van, mit kell tenni.

### R1 – Az API nem érhető el

1. A gépen: `docker compose -f compose.eles.yaml ps` – fut-e minden konténer, mikor indult újra, mi volt az utolsó telepítés?
2. `curl https://<cím>/api/health` és `/api/ready`: ha a health is hibás, a folyamat áll (napló: indítási hiba, például `KonfiguraciosHiba`); ha csak a ready, az adatbázis vagy a séma a gond (R2, illetve az utolsó migráció).
3. Ha az utolsó telepítés óta romlott el: visszaállítás az előző képre, a vizsgálat utána.

### R2 – Megugrott a hibaarány

1. A naplóban a `szint: ERROR` sorok útvonal (`utvonal`) szerint: egy végpont vagy minden?
2. Egy kérés teljes története a kérésazonosító (`keres`) szerint kereshető; a felhasználó a hibaüzenet mellett ezt is látja (`X-Request-ID`).
3. Ha minden végpont hibázik: adatbázis (kapcsolatok száma, tárhely), külső szolgáltatás (azonosítás). Ha telepítés után: visszaállítás.

### R3 – Lassú a nyilvános nézet

1. Az NFR-01 küszöbe 500 ms a 95. percentilisben. Nőtt-e a forgalom (`rn_keresek_total`), vagy csak a válaszidő?
2. Az adatbázis lassú lekérdezései (`pg_stat_statements`, ha elérhető); hiányzó index a szűrőfeltételekre (egység, téma, campus, időszak).
3. Átmenetileg: a gép erőforrásainak (processzor, memória) ellenőrzése, szükség esetén bővítése a gép gazdájával. A tartós megoldás pull requestben, teszttel.

### R4 – Akadozik az értesítések küldése

1. Fut-e a munkás? Ha nem, újraindítás; a sor magától kiürül, a kimenő sor miatt levél nem vész el (ADR-0005).
2. Ha fut: a munkás naplójában `küldés sikertelen` sorok – a hiba típusa (`hiba`) megmondja, hogy a levelezőszerver elérhetetlen, elutasít vagy hitelesítési gond van.
3. A végleg sikertelen értesítéseket (hat próbálkozás után) a levelezőszerver javítása után kézzel lehet újra sorba állítani: `UPDATE kimeno_ertesites SET probalkozas = 0, kovetkezo_probalkozas = now() WHERE elkuldve IS NULL;` – éles adatbázison ember futtatja, és feljegyzi.

## Incidens

**Incidens** minden olyan esemény, amely a felhasználók számára rontja a szolgáltatást vagy veszélyezteti az adatokat.

1. **Észlelés és bejelentés.** Aki észleli, a csapat csatornáján jelzi; egy ember átveszi az irányítást (incidensfelelős).
2. **Hatás csökkentése előbb, ok keresése utána.** Visszaállítás az előző kiadásra, a hibás funkció kikapcsolása.
3. **Személyes adat érintettsége.** Ha személyes adat sérülhetett (kiszivárgás, jogosulatlan hozzáférés, adatvesztés), az incidensfelelős azonnal értesíti az egyetem adatvédelmi tisztviselőjét. A felügyeleti hatóság felé a bejelentésről a GDPR 33. cikke szerint ő dönt; ennek határideje a tudomásszerzéstől számított 72 óra.
4. **Utólagos elemzés** a `docs/templates/incidens.md` sablonnal, a helyreállítás után, hibáztatás nélkül: a kérdés az, mi tette lehetővé a hibát, nem az, hogy ki hibázott.

## Az ágens szerepe az üzemeltetésben

| Az ágens… | Szabad? |
|:--|:--|
| kiexportált naplórészletet elemez, összefoglal, hipotézist javasol | igen |
| incidensjelentés vázlatát írja a sablonból | igen, ember átnézi |
| ütemezetten ellenőrzi a nyilvános végpontokat (`eles-ellenorzes.yml`) | igen, csak olvasva |
| javítást ír pull requestben, teszttel | igen, a szokásos kapukon át |
| éles adatbázishoz, titkokhoz, a géphez hozzáfér | nem |
| éles migrációt, visszaállítást, adatjavítást futtat | nem |

A naplórészletet átadás előtt ellenőrizzük: a napló személyes adatot nem tartalmaz (NFR-03), de egy hibaüzenet idézhet felhasználói bevitelt.
