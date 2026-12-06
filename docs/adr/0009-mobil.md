# ADR-0009: Mobil – PWA a webes felületből, Expo-alkalmazás a nyilvános API-ra, push az Expo szolgáltatásán át
Dátum: 2026-12-06 · Állapot: elfogadott

## Kontextus
A nyilvános naptárat sokan telefonról nézik. A webes felület reszponzív (10. modul), de nem telepíthető, és
hálózat nélkül üres. Egy követett rendezvény lemondásáról vagy változásáról értesítés kellene, bejelentkezés nélkül.
A csapat React- és TypeScript-tudású; natív (Swift, Kotlin) fejlesztő nincs.

## Döntés
- **PWA:** a webes felület manifestet és kézzel írt service workert kap (`web/src/pwa`). Stratégia: az oldalak és a
  nyilvános adatok hálózat előbb, gyorsítótár-tartalékkal; a hashelt fájlok gyorsítótár előbb; minden más kérés
  (bejelentkezett, módosító) érintetlen. A service worker döntései tiszta függvények, egységtesztekkel.
- **Natív alkalmazás:** Expo (React Native), TypeScript, csak a nyilvános API-ra. Navigációs könyvtár nélkül:
  két nézet (lista, részletek). Tesztek: Jest és React Native Testing Library.
- **Push:** Expo push token, a szerver a `kimeno_push` sorból küld az Expo push szolgáltatásának (legfeljebb 100
  üzenet kérésenként), 15 perc után ellenőrzi a nyugtákat, és a „DeviceNotRegistered” tokeneket törli.

## Megfontolt alternatívák
- **Csak PWA, webes pusht használva:** egy kódbázis, de az iOS a webes pusht csak a kezdőképernyőre tett
  webalkalmazásnak adja; az alkalmazásbolti jelenlét is szempont.
- **Natív alkalmazás két platformra:** a legjobb integráció, de két nyelv, két kódbázis, külön szaktudás.
- **Push közvetlenül az FCM-nek és az APNs-nek:** nincs közvetítő szolgáltató, de két hitelesítési és küldési
  folyamat; az Expo-token mindkettőt elfedi. A közvetítő harmadik fél: az üzenet csak a rendezvény címét és
  időpontját tartalmazza, személyes adatot nem.

## Következmények
- A push teszteléséhez fejlesztői build kell (az Expo Go az SDK 53 óta nem támogatja); a közzétételhez Apple- és
  Google-fejlesztői fiók.
- A nyilvános push-végpont visszaélésre csábíthat: sebességkorlát, tokenformátum-ellenőrzés, tokenenkénti korlát.
- A service worker hibája „beragadt” régi változatot okozhat: a `sw.js` nem gyorsítótárazható (nginx), a gyorsítótár
  neve építésenként változik.
