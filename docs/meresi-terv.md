# Mérési terv

Állapot: **mintamegoldás – tervezet** · Gazdája: vezető fejlesztő · Értelmezés: félévente, a csapat közösen

## Miért mérünk?

Hogy megítélhessük, mit hoz az ágenses fejlesztés a rendezvénynaptárnak: gyorsabban és megbízhatóbban szállítunk-e, jó-e a kód, és jól érzi-e magát a csapat. Nem azért, hogy egyéneket értékeljünk vagy rangsoroljunk. A mérőszámok nem célok: ha egy szám romlik, okot keresünk, nem bűnöst.

## Alapmérés

Az első mérés a tároló eddigi előzményeiből készül, visszamenőleg az első kiadásig. Ehhez képest nézzük a változást. Egy kisebb mintán – feladatonként öt-tíz pull requesten – a fejlesztő a munka előtt megbecsüli, mennyi ideig tart, utána feljegyzi a tényleges időt; ez mutatja meg, mennyire tér el az érzet a valóságtól.

## Mit mérünk?

| Terület | Mérőszám | Honnan? |
|:--|:--|:--|
| Átbocsátás (DORA) | változtatás átfutási ideje: commit → kiadás, medián | git-előzmény, GitHub Release-ek (`gh release list`) |
| | telepítési gyakoriság | GitHub Release-ek és a telepítések a docs/uzemeltetes.md szerint |
| | helyreállítási idő sikertelen telepítés után | incidenselemzések (docs/templates/incidens.md) |
| Instabilitás (DORA) | változtatási hibaarány: azonnali beavatkozást igénylő kiadások aránya | visszaállítások és javító kiadások (docs/kiadas.md) |
| | újramunka-arány: éles hiba miatti, nem tervezett kiadások aránya | PATCH-kiadások `fix` típusú commitokkal |
| Minőség | élesben talált hibák kiadásonként | „hiba” címkés issue-k |
| | mutációs pontszám trendje, lefedettségi küszöb | heti mutációs futás (`.github/workflows/mutacio.yml`), `make kodlefedettseg` |
| Folyamat | pull request mérete; nyitástól jóváhagyásig eltelt idő | `gh pr list --state merged --json additions,deletions,createdAt,mergedAt` |
| | kitöltött követelmény–teszt tábla és „MI-közreműködés” szakasz aránya | pull request leírások |
| Elégedettség (SPACE) | félévente öt kérdés, ötfokú skálán: elégedettség; terhelés; értem-e a kódot, amit beolvasztottam; tanultam-e; jól működik-e az átnézés | névtelen kérdőív |
| Költség | havi költés szállított specifikációnként | szervezeti költésjelentés, `/usage` |
| Üzleti cél | a nyilvános rendezvények hány százaléka jelenik meg a rendszeren keresztül (SPEC 001, K-01) | a termékgazda méri |

## Mit nem mérünk célként?

- kódsorok száma, pull requestek száma;
- a generált kód aránya, elhasznált tokenek, elfogadott javaslatok aránya – ezek legfeljebb azt mutatják, ki és mennyit használja az eszközt;
- semmilyen személyhez kötött bontás vagy rangsor.

## Hogyan értelmezzük?

Félévente a csapat együtt nézi meg a számokat. Az átbocsátást és az instabilitást mindig együtt: a gyorsabb szállítás csak akkor eredmény, ha nem jár több hibás kiadással. Egy romló mérőszám okkeresést indít; ha a mérésből szabálymódosítás következik, az pull requestben kerül a docs/mi-szabalyzat.md-be. Ahol egy mérőszám közelítés (például az újramunka-arány a commitok típusából), azt a jelentésben jelöljük.
