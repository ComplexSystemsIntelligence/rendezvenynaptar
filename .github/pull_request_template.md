<!-- A docs/templates/PR.md szerkezete, kiegészítve (6. modul, docs/agkezeles.md).
     Ágens is ebből írja a leírást; a szakaszokat ne hagyd ki, ha nem vonatkozik rá, írd: „nincs”. -->

## Mit és miért
<Egy-két mondat. Hivatkozás: specs/<azonosító>/SPEC.md. Hibajegy: Closes #<szám> (ha van).>

## Követelmény–teszt lefedettség
| Követelmény | Teszt | Állapot |
|---|---|---|
| REQ-010 | tests/api/test_bekuldes.py::test_req_010 | zöld |

## Kockázat
- Szerződés (docs/api/openapi.yaml): <nem változik / visszafelé kompatibilis / NEM kompatibilis – a commitban `!` és `BREAKING CHANGE:`>
- Migráció: <nincs / bővítő / adatot alakít át – a visszafordítás menete>
- Jogosultság, személyes adat, titok: <nincs érintve / mi és hogyan ellenőrizve>

## Ellenőrzés
- [ ] `make ellenorzes` és `make e2e` zöld; a CI (Ellenőrzés) zöld
- [ ] független átnézés a SPEC ellen (alágens), a jelzett hiányok kezelve
- [ ] nincs hatókörön kívüli változtatás; a commitok egy-egy logikai lépések (Conventional Commits)

## MI-közreműködés
<Mely részeket készítette ágens; mit ellenőrzött ember, és ki nézte át.>
