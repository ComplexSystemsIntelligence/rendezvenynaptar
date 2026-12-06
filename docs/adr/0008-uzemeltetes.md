# ADR-0008: Élesítés egy virtuális gépen Docker Compose-zal; egyszerű üzemeltetés
Dátum: 2026-12-06 · Állapot: elfogadott (a K-15…K-17 döntése alapján)

## Kontextus
A rendezvénynaptár egy webes API-ból, egy háttérfolyamatból (munkás), egy statikus felületből és egy
PostgreSQL-adatbázisból áll (ADR-0001, ADR-0005). Kis csapat üzemelteti. A termékgazda döntései
(2026-12-06): a rendszer egy virtuális gépen fusson, a gép helye nem szempont (K-15); nem üzemkritikus,
maradjon egyszerű (K-16); a mentéseket örökre megőrizzük (K-17).

## Döntés
- **Futtatás:** egy virtuális gép, Docker Compose (`compose.eles.yaml`): PostgreSQL, API, munkás, felület és
  egy Caddy, amely a tartománynévre automatikusan kér és megújít TLS-tanúsítványt. Az adatbázis kívülről
  nem érhető el. A konténerek leállás után újraindulnak (`restart: unless-stopped`).
- **Telepítés:** a CI által épített, a kiadás címkéjével ellátott képek (ADR-0007); a gépen a kiadás címkéjét
  kell átírni, majd: képek letöltése, migráció (`alembic upgrade head`), indítás. Mindig ember telepít.
- **Titkok:** a gépen lévő `.env.eles` fájlban, amely nem kerül a tárolóba; a tárolóban csak a minta
  (`.env.eles.example`) van.
- **Megfigyelés:** strukturált JSON-napló kérésazonosítóval (`docker compose logs`), `/api/health` és
  `/api/ready`, napi csak olvasó ellenőrzés a GitHubon (`eles-ellenorzes.yml`). A metrikavégpont és a
  riasztási szabályok megmaradnak, de élesben nincs megfigyelő kiszolgáló és ügyelet (K-16); helyben
  `make megfigyeles` indítja őket.
- **Mentés:** naponta logikai mentés (`pg_dump -Fc`) dátummal a `mentesek/` mappába; törlés nincs (K-17).
  A mappát a gépen kívülre is másolni kell. Visszaállítási próba havonta (REQ-305).

## Megfontolt alternatívák
- **Platformszolgáltatás (PaaS) EU-régióban** (az első javaslat, Render Blueprinttel): előnézeti környezet
  pull requestenként, felügyelt adatbázis időpontra visszaállítással, kevesebb üzemeltetési teher. A termékgazda
  a virtuális gépet választotta; a képek változatlanok, így a váltás később is lehetséges.
- **Konténerplatform (Kubernetes):** négy összetevőhöz aránytalan.
- **Prometheus és riasztáskezelő élesben:** a K-16 szerint fölösleges teher egy nem üzemkritikus rendszernél.

## Következmények
- A gép operációs rendszerének frissítése, a tűzfal (csak 80 és 443) és a lemez figyelése a gép gazdájáé.
- Előnézeti környezet nincs: a változásokat a CI és a helyi `docker compose --profile teljes` ellenőrzi.
- A mentések nőnek: a lemezhelyet és a gépen kívüli másolatot figyelni kell.
- Az örökre megőrzött mentésekben személyes adat is van, az adatbázisból már törölt is; ezt a K-18 rögzíti.
