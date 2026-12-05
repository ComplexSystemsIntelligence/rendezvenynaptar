# Architektúra

A rendezvénynaptár egyetlen telepíthető alkalmazás (moduláris monolit, [ADR-0001](adr/0001-modularis-monolit.md)),
PostgreSQL-adatbázissal ([ADR-0002](adr/0002-postgresql.md)), OpenID Connect-azonosítással ([ADR-0003](adr/0003-hitelesites-oidc.md))
és kézzel szerkesztett API-szerződéssel ([ADR-0004](adr/0004-szerzodes-elobb.md), [openapi.yaml](api/openapi.yaml)).
A diagramok a C4-modell első két szintjét követik.

## 1. Rendszerkontextus

```mermaid
flowchart LR
  munkatars([Munkatárs\nközös karbantartás]) --> rn
  komm([Kommunikációs munkatárs]) --> rn
  egysegazda([Egységgazda]) --> rn
  latogato([Látogató]) --> rn
  rn[[Rendezvénynaptár]] --> sso[(Egyetemi SSO\nOpenID Connect)]
  rn --> email[(E-mail-szolgáltatás)]
  honlap[(Egyetemi honlap)] --> rn
```

## 2. Konténerek

```mermaid
flowchart TB
  subgraph Kliensek
    web[Webes felület\nReact + TypeScript, SPA]
    mobil[Mobil\nPWA, majd Expo]
    widget[Honlapi widget\nbeágyazható JS]
  end
  subgraph Rendezvénynaptár
    api[API\nFastAPI, Python 3.12]
    worker[Háttérfeladatok\nértesítés, emlékeztető]
    db[(PostgreSQL 17)]
  end
  web -->|JSON/HTTPS| api
  mobil -->|JSON/HTTPS| api
  widget -->|/api/public, JSON| api
  api --> db
  worker --> db
  worker --> email[(E-mail)]
  api -->|OIDC| sso[(Egyetemi SSO)]
```

## 3. Az API belső moduljai

| Modul | Felelősség | Követelmények |
|---|---|---|
| `rendezvenyek` | rendezvény rögzítése, módosítása (naplózva), témák, campusok, ütközésfigyelés | REQ-001…005, REQ-201, REQ-202, REQ-204, REQ-205 |
| `igenyek` | szervezési és médiaigények, kommunikációs feladatlista | REQ-010, REQ-011, REQ-031, REQ-208 |
| `munkafolyamat` | állapotgép: közzététel, visszavonás, lemondás; napló | REQ-027, REQ-203, NFR-05 |
| `dokumentumok` | háttérdokumentumok, fájltár | REQ-207 |
| `kozzetetel` | nyilvános lista, nyilvános API, iCal, szűrés | REQ-040…043, REQ-101…103, REQ-206, NFR-03 |
| `jogosultsag` | azonosítás, egységtagság, szerepkörök | REQ-050, REQ-051, NFR-04 |

A jogosultsági modell az [ADR-0006](adr/0006-kozos-karbantartas.md) óta közös karbantartás: bármely bejelentkezett
munkatárs szerkeszthet; a szerepkör csak az egységtagságot (egységen belüli láthatóság) és a kommunikációs
feladatlistát dönti el. A felelősséget a mindenki számára látható napló adja.

Szabály: egy modul csak a másik modul szolgáltatásrétegét hívhatja, a tábláit nem.

## 4. A rendezvény állapotai

```mermaid
stateDiagram-v2
  [*] --> piszkozat
  piszkozat --> kozzetett: kozzetetel (REQ-203)
  kozzetett --> piszkozat: visszavonas (REQ-203)
  piszkozat --> lemondott: lemondas (REQ-027)
  kozzetett --> lemondott: lemondas
```

## 5. Adatmodell

```mermaid
erDiagram
  EGYSEG ||--o{ RENDEZVENY : szervez
  EGYSEG ||--o{ SZEREPKOR : ""
  FELHASZNALO ||--o{ SZEREPKOR : ""
  RENDEZVENY ||--|{ FELELOS : ""
  RENDEZVENY ||--o{ SZERVEZESI_IGENY : ""
  RENDEZVENY ||--o{ MEDIAIGENY : ""
  RENDEZVENY ||--o{ ALLAPOT_NAPLO : ""
  RENDEZVENY }o--|{ TEMA : "rendezveny_tema"
  RENDEZVENY }o--|{ CAMPUS : "rendezveny_campus"
  RENDEZVENY ||--o{ DOKUMENTUM : ""
  FELHASZNALO ||--o{ ALLAPOT_NAPLO : "végezte"
  EGYSEG { int id string nev string kar }
  FELHASZNALO { int id string nev string email string oidc_azonosito }
  SZEREPKOR { int id int felhasznalo_id int egyseg_id string szerep }
  RENDEZVENY { int id string cim timestamptz kezdes timestamptz befejezes string helyszin string lathatosag bool kiemelt string allapot timestamptz kozzeteve timestamptz modositva }
  TEMA { int id string nev }
  CAMPUS { int id string nev }
  DOKUMENTUM { int id int rendezveny_id string fajlnev string tipus bigint meret string tarolo_kulcs }
  FELELOS { int id int rendezveny_id string nev string email }
  SZERVEZESI_IGENY { int id int rendezveny_id string tipus string leiras string felelos_nev date hatarido }
  MEDIAIGENY { int id int rendezveny_id string tipus date hatarido string allapot }
  ALLAPOT_NAPLO { int id int rendezveny_id int felhasznalo_id string regi string uj string_array mezok timestamptz idopont }
```
