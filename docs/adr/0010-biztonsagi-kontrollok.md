# ADR-0010: Rétegzett biztonsági kontrollok ágenses fejlesztéshez
Dátum: 2026-12-06 · Állapot: elfogadott

## Kontextus
A rendezvénynaptár kódjának nagy részét ágens írja. Független vizsgálatok szerint a nyelvi modellek által
generált kód jelentős része elbukik biztonsági ellenőrzéseken, és a modellek nem létező csomagneveket is
javasolnak. Egyetlen kontroll (például az emberi átnézés) ezért nem elég: a hibát több, különböző elven működő
réteg közül legalább egynek meg kell fognia.

## Döntés
Mélységi védelem, a hiba keletkezéséhez közeli rétegektől a kiadásig:
1. **Az ágens munkája közben:** PreToolUse-hookok – tesztvédelem (13. modul) és titokvédelem; a „kész” hook a
   gyors kört (ruff, mypy, adatbázis nélküli tesztek) futtatja.
2. **A pull requesten:** CI-kapu (ADR-0007) mypy-jal; titokkeresés a teljes előzményen (gitleaks); CodeQL;
   tájékoztató Claude-átnézés és szükség szerint `/security-review`; emberi átnézés.
3. **A futó rendszerben:** biztonsági fejlécek (CSP, HSTS…), sebességkorlát, jogosultság-ellenőrzés a
   backendben, személyes adat nélküli napló.
4. **Időben:** heti függőségvizsgálat, Dependabot, SBOM minden kiadáshoz, SECURITY.md a bejelentéshez.
5. **MI-specifikus:** az MCP-szerver csak olvas, és jelzi, hogy a szabad szöveg adat; új függőséget csak a
   csomagregiszterben ellenőrzött névvel veszünk fel.

## Megfontolt alternatívák
- **Kereskedelmi alkalmazásbiztonsági platform:** több szabály és kezelőfelület, de költség és kötöttség; egy
  nyílt forrású tárolónál a CodeQL és a gitleaks ingyenes.
- **Minden ellenőrzés kapuként:** a függőségvizsgálat új figyelmeztetése nem a pull request hibája, ezért hetente fut.

## Következmények
- A CI hosszabb (CodeQL), de párhuzamosan fut.
- A hookok hamis riasztást adhatnak; a titokvédelem tesztje ezért a titkot darabokból építi fel.
