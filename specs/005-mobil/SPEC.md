# SPEC 005: Mobil – telepíthető webalkalmazás és Expo-alkalmazás push-értesítéssel

Állapot: **mintamegoldás – jóváhagyva (J1)** · Jóváhagyta: dr. Abonyi János, 2026-12-06 (a munka önálló folytatására adott felhatalmazással; a feltételezések a 6. pontban)
Kockázati osztály: **R2** (nyilvános, hitelesítés nélküli végpont; eszközazonosító tárolása) · Kapcsolódó: SPEC 001 (NFR-02, NFR-03), SPEC 002, ADR-0005, ADR-0009

## 1. Cél
A nyilvános naptár telefonon is kényelmesen használható legyen: a webes felület telepíthető és hálózat nélkül
is olvasható (PWA); egy egyszerű natív alkalmazás listázza a rendezvényeket, és értesít, ha egy követett
rendezvény elmarad vagy megváltozik.

## 2. Hatókör
Benne: PWA (manifest, service worker, offline olvasás), Expo-alkalmazás (lista, campusszűrő, részletek,
követés), push-feliratkozás bejelentkezés nélkül, push-küldés az Expo szolgáltatásán át.
Nem része: bejelentkezés és szerkesztés mobilon (a webes felület reszponzív), webes push a PWA-ban,
az alkalmazásbolti közzététel (kézi lépés, a 11. fejezet leírja).

## 3. Követelmények
- REQ-401 [M] A webes felület telepíthető: manifest (magyar név, ikonok 192 és 512 képpontban, önálló megjelenítés) és service worker.
- REQ-402 [M] Hálózat nélkül a legutóbb betöltött nyilvános naptár olvasható, és a felület ezt szövegesen jelzi; bejelentkezett kérés válasza és személyes adat nem kerül a böngésző gyorsítótárába.
- REQ-403 [M] A mobilalkalmazás a közelgő nyilvános rendezvényeket listázza, campus szerint szűrhetően, és megmutatja egy rendezvény adatait, az időpontot Europe/Budapest zónában.
- REQ-404 [M] Egy eszköz bejelentkezés nélkül követhet egy nyilvános, közzétett rendezvényt; a szerver csak az eszköz push-tokenjét és a rendezvény azonosítóját tárolja.
- REQ-405 [M] A követés megszüntethető; a token nem kerül URL-be.
- REQ-406 [M] Amikor egy követett rendezvényt lemondanak, vagy közzétett állapotban megváltozik az időpontja vagy a helyszíne, a rendszer a követő eszközöknek push-értesítést küld (a változás tranzakciójában sorba állítva).
- REQ-407 [M] Az érvénytelenné vált tokent („DeviceNotRegistered”) a rendszer törli; a véget ért rendezvények feliratkozásai egy nappal a befejezés után törlődnek.

## 4. Elfogadási kritériumok
- AC-402a (REQ-402) Adott egy betöltött nyilvános naptár; amikor a böngésző hálózat nélkül újratölti; akkor ugyanazok a rendezvények látszanak, és megjelenik a „Nincs hálózati kapcsolat” szöveg.
- AC-404a (REQ-404) Adott egy piszkozat vagy egyetemi láthatóságú rendezvény; amikor egy eszköz feliratkozik rá; akkor 404 a válasz.
- AC-406a (REQ-406) Adott egy rendezvény két követővel; amikor lemondják; akkor mindkét eszköznek egy-egy „Elmarad: …” üzenet kerül a sorba.
- AC-407a (REQ-407) Adott egy elküldött üzenet; amikor 15 perc után a nyugta „DeviceNotRegistered”; akkor a token feliratkozásai törlődnek.

## 5. Nem funkcionális követelmények
- NFR-08 A nyilvános push-végpontok a nyilvános API sebességkorlátja alatt vannak; egy token legfeljebb 200 rendezvényt követhet.
- NFR-09 A mobilalkalmazás szövege legalább 16 pontos, az érintési felületek legalább 44 pontosak, az állapotot szöveg is jelzi (WCAG 2.2 szellemében, NFR-02).

## 6. Feltételezések (a termékgazda felülbírálhatja)
- A push-értesítést a lemondás és a közzétett rendezvény időpontjának vagy helyszínének változása váltja ki; más mezők változása nem.
- A mobilalkalmazás csak a nyilvános rendezvényeket mutatja; a munkatársak a reszponzív webes felületet használják.
- A push-küldés az Expo push szolgáltatásán át megy (ADR-0009); élesben a munkás `PUSH_KULDES=igen` beállítással küld.
