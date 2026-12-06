# ADR-0001: Moduláris monolit egyetlen FastAPI-alkalmazással
Dátum: 2026-12-05 · Állapot: elfogadott

## Kontextus
A rendezvénynaptárt kis csapat fejleszti és üzemelteti (2–4 fő, részben oktatási céllal). A SPEC 001
követelményei egyetlen üzleti területet fednek le (rendezvények, igények, jóváhagyás, közzététel), a
várható terhelés alacsony (NFR-01: 2000 rendezvény, egyetemi látogatottság). A mobil és a honlap
ugyanazt az adatot olvassa.

## Döntés
Egyetlen telepíthető FastAPI-alkalmazás (moduláris monolit), belső modulokra bontva:
`rendezvenyek`, `igenyek`, `jovahagyas`, `kozzetetel`, `jogosultsag`. A modulok csak egymás
szolgáltatásrétegén keresztül hívják egymást, a másik modul tábláit közvetlenül nem érik el.
Az értesítések és emlékeztetők háttérfeladatként, ugyanabból a kódbázisból futnak (11. modul).

## Megfontolt alternatívák
- **Mikroszolgáltatások** (külön szolgáltatás a rendezvényeknek, értesítéseknek, közzétételnek): független
  skálázás és telepítés – de hálózati hívások, elosztott tranzakciók, több telepítési egység, nagyobb
  üzemeltetési teher; a csapat méretéhez és a terheléshez képest indokolatlan.
- **Backend-szolgáltatás (BaaS), pl. Supabase**: gyors indulás – de a jóváhagyási munkafolyamat és a
  szervezeti jogosultságok egyedi logikája nagy része adatbázis-szabályokba és függvényekbe kerülne,
  ami nehezebben tesztelhető és oktatható.

## Következmények
- Egy telepítési egység, egy adatbázis, egyszerű helyi fejlesztés és CI.
- A modulhatárokat kódellenőrzés védi (import-szabály a kódelemzőben, 14. modul); ha később egy modult
  ki kell emelni, a szolgáltatásréteg a természetes vágási pont.

## MI-közreműködés
A tervezetet Claude Code készítette plan módban a SPEC 001 alapján; átnézte és jóváhagyta: dr. Abonyi János.
