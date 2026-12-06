# ADR-0005: Értesítések kimenő sorral (outbox) és háttérfolyamattal
Dátum: 2026-12-05 · Állapot: elfogadott

## Kontextus
A SPEC 001 állapotváltásai értesítést küldenek (REQ-021, -024, -027), a SPEC 002 ezt megbízhatóvá teszi
(REQ-090). A kérésen belüli közvetlen e-mail-küldés két hibát hordoz: ha a tranzakció a küldés után
visszagörgetődik, olyan állapotról megy levél, amely nem jött létre; ha a levelezőszerver lassú vagy nem
elérhető, a felhasználó vár, vagy az állapotváltás is elbukik.

## Döntés
- Az értesítés a kérés tranzakciójában a `kimeno_ertesites` táblába kerül (transactional outbox).
- Egy háttérfolyamat (`python -m app.munkas`, ugyanabból a kódbázisból, ADR-0001) csomagonként küldi,
  `FOR UPDATE SKIP LOCKED` zárral, hogy több példány se küldje kétszer; hibánál exponenciális várakozással,
  legfeljebb hat alkalommal próbálkozik.
- A REQ-026 emlékeztetőt ugyanez a folyamat állítja elő; a K-03 döntéséig beállítással kapcsolható.

## Megfontolt alternatívák
- **Üzenetközvetítő (például RabbitMQ):** a jelenlegi léptékhez fölösleges üzemeltetési teher; a kimenő sor
  később ráköthető.
- **A keretrendszer háttérfeladata a kérés végén:** egyszerű, de folyamatleállásnál elvész, és nem próbálkozik újra.

## Következmények
- Az értesítés legalább egyszer megy el; egy ritka hibánál (küldés után, a véglegesítés előtt leálló munkás)
  kétszer is elmehet – e-mailnél ez elfogadható.
- Kell egy második futó folyamat (a 16. modul telepítési leírásában).

## MI-közreműködés
A tervezetet Claude Code készítette; az alternatívák közül a döntést ember hozta. Jóváhagyta: dr. Abonyi János.
