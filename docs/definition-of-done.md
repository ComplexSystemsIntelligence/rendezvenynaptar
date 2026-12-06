# Indíthatóság és készültség

Két közös megállapodás arról, mikor kezdhetünk el és mikor fejezhetünk be egy tételt. Az indíthatóság a J1 (specifikáció) és a J2 (terv), a készültség tételenként a J3 (commit) és a J4 (átnézés és beolvasztás), kiadásonként a J5 (kiadás) feltételeit gyűjti össze. Mindkettő a csapaté: módosítani pull requestben, a csapat jóváhagyásával lehet. Ahol lehet, nem szabályként, hanem automatikus ellenőrzésként (hook, CI) érvényesítjük; ami ember dolga, azt megnevezzük.

## Indíthatóság (Definition of Ready)

Egy tétel akkor kerülhet az Indítható oszlopba, ha

1. felhasználói történet, és szerepel a backlogban és a történettérképen;
2. a kockázati osztálya (R0, R1, R2) rögzítve van;
3. van elfogadási kritériuma: R0–R1 kis tételnél a jegyben, Given–When–Then formában; R1 funkciónál és R2-nél a `specs/<azonosító>-<név>/SPEC.md`-ben;
4. R1 funkciónál és R2-nél a SPEC.md-t a termékgazda jóváhagyta (J1);
5. a nyitott kérdéseknek felelőse van, és egyik sem akadályozza a kezdést;
6. kimondtuk, mi nem tartozik bele (nem-célok);
7. a megvalósításhoz jóváhagyott terv van (J2): kis, önállóan ellenőrizhető lépések, tesztstratégia, kockázat; R2-nél visszaállítási terv is;
8. a tesztkörnyezet és a tesztadat rendelkezésre áll, titok nincs a tárolóban.

R0 (felfedező) tétel külön ágon, rövid célleírással indulhat; termékbe csak specifikációval kerülhet.

## Készültség (Definition of Done) – tételenként

Egy tétel akkor kerülhet a Kész oszlopba, ha

1. **minden követelményéhez van automatikus teszt**, a teszt neve vagy leírása hivatkozik a REQ-azonosítóra, és a pull request követelmény–teszt táblázata ezt mutatja;
2. **minden ellenőrzés zöld**: a CLAUDE.md „Parancsok” szakaszában felsorolt tesztek és kódelemzők – a bizonyíték a futás kimenete, nem állítás;
3. **a tesztek nem gyengültek**: jóváhagyott tesztből ellenőrzés nem tűnt el, és nem került ki a futásból emberi jóváhagyás nélkül;
4. **a változtatás kis lépésekben készült**: a commitok a Conventional Commits szerint, REQ-hivatkozással; a fő ágra közvetlenül nem került semmi;
5. **független átnézés történt**: egy friss kontextusú ágens a SPEC ellen, és legalább egy ember (R2-nél kettő, egyikük a biztonsági szempontokat képviseli) átnézte és jóváhagyta (J4: átnézés és beolvasztás – a beolvasztáshoz zöld CI is kell);
6. **nincs hatókörön kívüli változtatás**; ami a megvalósítás közben a SPEC-től eltért, az a SPEC.md-ben is módosult, és a jóváhagyó újra ránézett;
7. **a minőségi követelmények teljesülnek**: személyes adat nem kerül naplóba és nyilvános felületre; új nézetnél az automatikus akadálymentességi ellenőrzés nem jelez súlyos hibát;
8. **a dokumentáció követi a változást**: CLAUDE.md, a docs/ megfelelő fájlja, a nyilvános API szerződése, ha érintett;
9. **az MI-közreműködés jelölve van** a pull request leírásában: mit készített ágens, ki nézte át.

## Készültség – kiadásonként

Egy kiadás akkor kész, ha minden tétele teljesíti a fentieket, és

1. a fő ág ellenőrzése zöld;
2. a kiadási jegyzetet ember átnézte, a nem visszafelé kompatibilis változásokat és a migrációkat külön megnevezve;
3. a visszaállítás módja le van írva (R2-nél ki is próbáltuk);
4. a kiadást ember hozza létre (J5).

## Hogyan szigorodik

A készültség feltételei a projekt eszközeivel együtt erősödnek. Egy feltétel ellenőrzése, ha lehet, átkerül az emberi figyelemből egy géppel ellenőrzött lépésbe: a tesztvédelem és a „kész” ellenőrzése hookba, a zöld ellenőrzés a CI-kapuba, a fő ág védelme a tároló beállításaiba. Új feltétel akkor kerül ide, ha egy visszatekintés olyan hibát talált, amelyet a meglévők nem fogtak meg.
