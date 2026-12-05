# ADR-0008: Élesítés PaaS-en EU-régióban, megfigyelhetőség saját metrikákkal
Dátum: 2026-12-06 · Állapot: javasolt (a K-15 döntésére vár)

## Kontextus
A rendezvénynaptár egy webes API-ból, egy háttérfolyamatból (munkás), egy statikus felületből és egy
PostgreSQL-adatbázisból áll (ADR-0001, ADR-0005). Kis csapat üzemelteti, külön üzemeltetői szerepkör nélkül.
Személyes adatot kezel (felelősök neve, e-mail-címe), ezért az adatkezelés helye és a visszaállíthatóság
jogi követelmény is (GDPR 32. cikk). Az éles környezetet ember telepíti (ADR-0007).

## Döntés
- **Platform:** platformszolgáltatás (PaaS) konténerekkel és felügyelt PostgreSQL-lel, EU-régióban. A minta a
  Render Blueprintje (`render.yaml`, Frankfurt): három szolgáltatás (API, munkás, felület) és egy adatbázis,
  amely csak a belső hálózatról érhető el. A konfiguráció a tárolóban él, a CI a platform sémájával ellenőrzi.
- **Építés és telepítés:** a platform a tároló Dockerfile-jaiból épít; előnézeti környezet minden pull
  requesthez automatikusan, az éles telepítés kézi (`autoDeployTrigger: off`). A migráció a telepítés előtti
  lépés (`preDeployCommand`), forgalmat csak a `/api/ready`-n átment példány kap.
- **Megfigyelhetőség:** strukturált JSON-napló kérésazonosítóval a szabványos kimeneten (a platform gyűjti);
  Prometheus-metrikák a négy aranyjel szerint, a telítettséget a kimenő értesítések sora jelzi; riasztási
  szabályok a tárolóban, teendővel (docs/uzemeltetes.md). Elosztott nyomkövetés (OpenTelemetry) most nem kell:
  egy kérés egy folyamaton belül marad.
- **Mentés:** a felügyelt adatbázis időpontra visszaállítása (PITR), ezen felül heti logikai mentés a
  platformtól független helyre; havi visszaállítási próba szkripttel (REQ-305).
- **Az ágens helye:** az ágensnek nincs éles hozzáférése (alapelvek, 7. pont); kiexportált naplót elemezhet,
  incidensjelentést vázolhat, a nyilvános végpontokat ütemezetten ellenőrizheti.

## Megfontolt alternatívák
- **Egyetemi virtuális gép (IaaS):** az adat házon belül marad, de az operációs rendszer, a mentés, a TLS és a
  frissítések a csapatra hárulnak. Ha a K-15 ezt választja, a konténerképek és a Compose-leírás változatlanul
  használhatók.
- **Konténerplatform (Kubernetes):** rugalmasabb, de egy négy összetevős rendszerhez aránytalanul sok üzemeltetési
  tudást kíván.
- **Szerver nélküli futtatás:** a munkás folyamatosan fut, és az adatbázis-kapcsolatok kezelése rövid életű
  példányokkal bonyolultabb; nem illik ehhez a felépítéshez.
- **A CI által épített kép telepítése:** pontosan az ellenőrzött kép kerülne élesbe, de az előnézeti környezet
  a pull request kódját nem látná. A két Dockerfile és a zárolt függőségek miatt a különbség kicsi.

## Következmények
- A platform havidíjas; a költség a példányok méretétől és számától függ, havonta felülvizsgáljuk.
- A szolgáltató az Egyesült Államokban bejegyzett; az adatfeldolgozói szerződést és az adattovábbítás
  jogalapját az adatvédelmi tisztviselő vizsgálja (K-15).
- A riasztások küszöbei technikai javaslatok, amíg a K-16 el nem dől.
