---
paths:
  - "web/src/pwa/**"
  - "mobile/**"
  - "api/app/modulok/push/**"
---

# Mobil (12. modul, SPEC 005, ADR-0009)

- A service worker döntései a web/src/pwa/strategia.ts-ben, tesztelve; bejelentkezett vagy módosító kérést soha ne gyorsítótárazz
- A mobilalkalmazás (mobile/) csak a nyilvános API-t használja; függőséget `npx expo install`-lal vagy az SDK bundledNativeModules szerinti változattal adj hozzá
- Push csak a kimenő sorba (app/modulok/push/service.py), a változás tranzakciójában; a küldés a munkás dolga
- `make test-mobil` · a push valódi eszközön, fejlesztői builddel próbálható ki
