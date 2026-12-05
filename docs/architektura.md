# Architektúra

A rendezvénynaptár egyetlen telepíthető alkalmazás (moduláris monolit, [ADR-0001](adr/0001-modularis-monolit.md)),
PostgreSQL-adatbázissal ([ADR-0002](adr/0002-postgresql.md)), OpenID Connect-azonosítással ([ADR-0003](adr/0003-hitelesites-oidc.md))
és kézzel szerkesztett API-szerződéssel ([ADR-0004](adr/0004-szerzodes-elobb.md), [openapi.yaml](api/openapi.yaml)).
A diagramok a C4-modell első két szintjét követik.

## 1. Rendszerkontextus

```mermaid
flowchart LR
  szervezo([Szervező]) --> rn
  jovahagyo([Jóváhagyó]) --> rn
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
| `rendezvenyek` | rendezvény rögzítése, módosítása, ütközésfigyelés | REQ-001…005, REQ-022 |
| `igenyek` | szervezési és médiaigények | REQ-010, REQ-011, REQ-030, REQ-031 |
| `jovahagyas` | állapotgép, jóváhagyás, visszaküldés, lemondás, napló | REQ-020…028, NFR-05 |
| `kozzetetel` | nyilvános lista, nyilvános API | REQ-040…043, NFR-03 |
| `jogosultsag` | azonosítás, szerepkörök, ellenőrzés | REQ-025, REQ-050, REQ-051, NFR-04 |

Szabály: egy modul csak a másik modul szolgáltatásrétegét hívhatja, a tábláit nem.

## 4. A rendezvény állapotai

```mermaid
stateDiagram-v2
  [*] --> piszkozat
  piszkozat --> bekuldott: bekuldes (REQ-020)
  bekuldott --> piszkozat: visszavonas (REQ-022)
  bekuldott --> jovahagyott: jovahagyas (REQ-023)
  bekuldott --> visszakuldott: visszakuldes + indoklás (REQ-024)
  visszakuldott --> bekuldott: bekuldes
  piszkozat --> lemondott: lemondas (REQ-027)
  bekuldott --> lemondott: lemondas
  jovahagyott --> lemondott: lemondas
  visszakuldott --> lemondott: lemondas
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
  FELHASZNALO ||--o{ ALLAPOT_NAPLO : "végezte"
  EGYSEG { int id string nev string kar }
  FELHASZNALO { int id string nev string email string oidc_azonosito }
  SZEREPKOR { int id int felhasznalo_id int egyseg_id string szerep }
  RENDEZVENY { int id string cim timestamptz kezdes timestamptz befejezes string helyszin string lathatosag bool kiemelt string allapot }
  FELELOS { int id int rendezveny_id string nev string email }
  SZERVEZESI_IGENY { int id int rendezveny_id string tipus string leiras string felelos_nev date hatarido }
  MEDIAIGENY { int id int rendezveny_id string tipus date hatarido string allapot }
  ALLAPOT_NAPLO { int id int rendezveny_id int felhasznalo_id string regi string uj timestamptz idopont }
```
