# ADR-0003: Hitelesítés OpenID Connecttel, szerepkörök a saját adatbázisban
Dátum: 2026-12-05 · Állapot: elfogadott

## Kontextus
A felhasználók egyetemi munkatársak (REQ-050); jelszót nem akarunk tárolni. A szerepkörök szervezeti
egységenként különböznek, és az egységgazda osztja ki őket (REQ-051), ezért nem az azonosítás
szolgáltatójától jönnek.

## Döntés
- Azonosítás: OpenID Connect (az egyetemi azonosítási szolgáltató), a backend a kódcsere (authorization code
  + PKCE) folyamat után saját, rövid élettartamú munkamenetet ad ki HttpOnly sütiben.
- Jogosultság: a `szerepkor` tábla (felhasználó × szervezeti egység × szerep) a saját adatbázisban; minden
  módosító végpont a szolgáltatásrétegben ellenőrzi (NFR-04).
- Fejlesztés és teszt: az `AUTH_MODE=fejlesztoi` beállítás egy helyi, csak tesztfelhasználókat ismerő
  azonosítót kapcsol be; élesben ez a mód nem indítható (konfigurációs ellenőrzés).

## Megfontolt alternatívák
- **Saját felhasználónév–jelszó**: jelszókezelési és biztonsági teher, felesleges egyetemi SSO mellett.
- **Szerepkörök az SSO-csoportokból**: kevesebb adminisztráció – de a szervezeti egységenkénti szerepeket
  az egyetemi címtár nem tartja nyilván, és az egységgazda nem módosíthatná.

## Következmények
- A jogosultsági logika tesztelhető a saját kódban (8. és 12. modul).
- A fejlesztői azonosítási mód veszélyes, ha élesbe kerül: induláskor ellenőrzött tiltás és teszt (13. modul).

## MI-közreműködés
A tervezetet Claude Code készítette; a fejlesztői mód tiltásának igényét az átnézés vetette fel. Jóváhagyta: dr. Abonyi János.
