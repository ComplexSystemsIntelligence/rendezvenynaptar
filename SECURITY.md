# Biztonsági hibák bejelentése

Ha biztonsági hibát találsz a rendezvénynaptárban, kérjük, **ne nyiss róla nyilvános issue-t**. Jelentsd a
GitHub privát sebezhetőség-bejelentési felületén (Security → Report a vulnerability), és írd le:

- melyik komponensben (API, felület, mobilalkalmazás, MCP-szerver, telepítés) és melyik változatban;
- hogyan reprodukálható, lépésenként;
- mi a lehetséges hatás (például személyes adat kiszivárgása, jogosulatlan módosítás).

A bejelentést megerősítjük, a javítást pull requestben, a szokásos ellenőrzéseken át készítjük el, és a javított
kiadás után közösen döntünk a nyilvánosságra hozatalról. Ha személyes adat érintett lehet, az üzemeltetési
kézikönyv incidens-szakasza szerint járunk el (docs/uzemeltetes.md).

A kontrollok áttekintése: docs/biztonsag.md.
