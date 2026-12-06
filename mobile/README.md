# A rendezvénynaptár mobilalkalmazása (Expo, 12. modul)

A nyilvános rendezvények listája campus szerinti szűréssel, a rendezvény adatai, és a követés: a követett
rendezvényről push-értesítés jön, ha elmarad, vagy változik az időpontja vagy a helyszíne (SPEC 005, ADR-0009).
Bejelentkezés nincs; az alkalmazás csak a nyilvános API-t használja.

```bash
npm ci
EXPO_PUBLIC_API_CIM=http://<gép-IP>:8000 npx expo start   # Expo Go vagy fejlesztői build a telefonon
npm test          # Jest + React Native Testing Library
npm run tipusok   # TypeScript
```

- Az API címe: `EXPO_PUBLIC_API_CIM` (a telefonról a fejlesztő gépe IP-címén érhető el, nem `localhost`-on).
- A push-értesítéshez valódi eszköz és fejlesztői build kell (`eas build --profile development`); szimulátoron
  és Expo Go-ban a token nem kérhető le, az alkalmazás ezt szövegesen jelzi.
- A szerver oldalán a munkás `PUSH_KULDES=igen` beállítással küld (docs/uzemeltetes.md).
- Közzététel: EAS Build és EAS Submit; a lépések a kézikönyv 12. fejezetében.
