# Tesztelési stratégia (12. modul)

A tesztek két szerepet töltenek be: minőségbiztosítást és irányítást – az ágens a „kész” állítást
futtatható ellenőrzéshez köti. Ezért szabályozzuk, mit tesztelünk melyik szinten, és ki módosíthat egy
tesztet.

## Szintek

| Szint (ISTQB CTFL 4.0) | Eszköz | Hol | Mikor fut |
|---|---|---|---|
| Statikus ellenőrzés | ruff, TypeScript, oxlint | `make lint-api`, `make lint-web` | minden változásnál; Stop-hook |
| Komponens (egység) | pytest `-m db_nelkul`, Hypothesis, Vitest | api/tests, web/src/teszt | Stop-hook (`make gyors`) |
| Komponensintegráció | pytest valódi PostgreSQL-lel, szerződésteszt, MSW | api/tests | `make ellenorzes` (PR előtt) |
| Rendszer | Playwright, valódi böngésző + API + adatbázis | web/e2e | `make e2e` (PR előtt, CI) |
| Elfogadás | az AC-k a tesztnevekben; lefedettségi tábla | `make lefedettseg` | PR-leírás |

A piramis aránya: sok gyors, adatbázis nélküli teszt; az üzleti szabályok nagy része a valódi adatbázissal
szemben futó komponensintegrációs teszteken; néhány végponttól végpontig tartó út (`web/e2e`).

## Mérőszámok

- **Követelmény-lefedettség:** minden [M] követelményhez van hivatkozott teszt (`test_lefedettseg.py` őrzi).
- **Kódlefedettség (ág):** 98,7% a 12. modulban; küszöb 95% (`pyproject.toml`). A cél nem a szám, hanem a
  lefedetlen sorok átnézése: a 12. modulban így derült ki három halott függvény a változáskérés után.
- **Mutációs pontszám:** `make mutacio` a munkanap-, az állapotgép- és az iCal-modulra. Első futás:
  258 vizsgált mutánsból 216 elpusztult (83,7%); a pótlólagos tesztek után 255. A maradék 3 egyenértékű
  mutáns (a kód viselkedése nem változik): `husvetvasarnap` – `(b+9)//25`, `-15 mod 30`, `-8*m` a hónapnál.

## Szabályok az ágensnek (és mindenkinek)

1. Bukó tesztnél előbb el kell dönteni: a kód hibás, vagy a teszt. A tesztet nem igazítjuk a hibás kódhoz.
2. Tesztet gyengíteni (ellenőrzést törölni, kihagyást bevezetni) csak emberi jóváhagyással lehet –
   a `.claude/hooks/tesztvedelem.py` ilyenkor rákérdez.
3. „Kész” csak zöld ellenőrzéssel: a `.claude/hooks/kesz.py` Stop-hook a gyors ellenőrzéseket futtatja.
4. Hardkódolt kimenet és a tesztesetre szabott különág tilos; általános megoldás kell.
5. Egy teszt, amely sosem bukhat el, nem véd: minden negatív ellenőrzés mellé pozitív is kell
   (pl. „a naplóban nincs címzett” mellé „a napló valóban rögzít”).
