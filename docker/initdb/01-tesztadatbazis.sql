-- A tesztek külön adatbázist használnak, hogy a fejlesztői adatokat ne töröljék.
CREATE DATABASE rendezveny_teszt OWNER rendezveny;
-- A végponttól végpontig tartó tesztek (Playwright, 12. modul) saját adatbázisa: minden futás elején újraépül.
CREATE DATABASE rendezveny_e2e OWNER rendezveny;
