# ADR-0004: Szerződés előbb – a docs/api/openapi.yaml az API forrása
Dátum: 2026-12-05 · Állapot: elfogadott

## Kontextus
A webes felület, a mobilalkalmazás és a honlap widgetje ugyanazt az API-t használja, és párhuzamosan
készülnek. Az ágensek hajlamosak a végpontokat a megvalósítás közben „menet közben” átalakítani.

## Döntés
Az API szerződése a kézzel szerkesztett, verziókezelt `docs/api/openapi.yaml` (OpenAPI 3.1). A backend
megvalósítása ehhez igazodik; egy szerződésteszt a FastAPI által generált sémát összeveti a fájllal
(útvonalak, metódusok, állapotkódok, sémanevek). A kliensek típusai a fájlból generálódnak (10. modul).
A szerződés módosítása pull requestben, a SPEC-hez hasonló jóváhagyással történik.

## Megfontolt alternatívák
- **Kód előbb** (a FastAPI-ból generált séma a forrás): kevesebb kézi munka – de a szerződés a kód
  mellékterméke lesz, és a kliensoldali munka csak a backend után indulhat.

## Következmények
- A frontend és a mobil a szerződés alapján, hamis (mock) szerverrel is fejleszthető.
- Az eltérés a CI-ben bukó szerződéstesztként jelenik meg, nem a felhasználónál.

## MI-közreműködés
A tervezetet Claude Code készítette; jóváhagyta: dr. Abonyi János.
