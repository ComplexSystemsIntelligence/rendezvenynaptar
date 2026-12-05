# Kiadás és visszaállítás (14. modul, ADR-0007)

## Verziózás
Szemantikus verziózás (MAJOR.MINOR.PATCH): MAJOR, ha a nyilvános API vagy a szerződés nem visszafelé kompatibilis
módon változik (például a 0.5.0-s szerződés a közös karbantartásnál); MINOR új funkciónál; PATCH javításnál.
A tankönyv modulcímkéi (`m12-kesz` stb.) ettől függetlenek: oktatási állapotokat jelölnek.

## Kiadás lépései
1. A main ág zöld (Ellenőrzés munkafolyamat), és a szerződés verziója a `docs/api/openapi.yaml`-ban a megfelelő.
2. Kiadási jegyzet: `/fejlesztoi-keszlet:release-notes` a legutóbbi kiadás óta összefésült pull requestekből;
   ember nézi át, különösen a „nem visszafelé kompatibilis” részt és a migrációkat.
3. GitHub Release létrehozása új címkével (`vX.Y.Z`) – ezt ember teszi. A `Kiadás` munkafolyamat a képeket a címkével
   feltölti, és a kiadáshoz csatolja a követelmény–teszt táblát.
4. Telepítés: migráció (`alembic upgrade head`) a régi kód futása mellett, utána az új változat – lépésenként a docs/uzemeltetes.md szerint.

## Visszaállítás
- **Kód:** az előző címkéjű képek újratelepítése (`…-api:vX.Y.(Z-1)`).
- **Adatbázis:** csak akkor kell visszafelé migrálni, ha az új migráció a régi kóddal nem kompatibilis. Ezért a
  migrációk *bővítő* jellegűek legyenek (előbb új oszlop, a régi később törlődik); a visszafordító (`downgrade`) ág
  minden migrációban tesztelt, de adatvesztéssel járhat (például a 0006-os migrációé).
- **Döntés:** a visszaállításról ember dönt; a tünet, az ok és a döntés a hibajegyzőkönyvbe kerül.
