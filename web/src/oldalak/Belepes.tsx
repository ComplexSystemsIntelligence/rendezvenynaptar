/** Fejlesztői bejelentkezés (AUTH_MODE=fejlesztoi). Élesben az egyetemi SSO váltja fel (10. modul). */
import { useNavigate } from "react-router";
import { useAzonositas } from "../azonositas";

const TESZTFELHASZNALOK = [
  ["szervezo@pelda.hu", "Szervező Szilvia – az Informatikai Intézet tagja"],
  ["munkatars@pelda.hu", "Munkatárs Márton – szerepkör nélkül"],
  ["komm@pelda.hu", "Kommunikációs Kata – kommunikáció (médiaigények)"],
  ["gazda@pelda.hu", "Egységgazda Ede – egységgazda"],
  ["gtk@pelda.hu", "GTK Gábor – a GTK tagja"],
];

export function Belepes() {
  const { frissit } = useAzonositas();
  const navigal = useNavigate();
  const belep = async (email: string) => {
    await fetch(`${location.origin}/api/fejlesztoi/bejelentkezes?email=${encodeURIComponent(email)}`, { credentials: "include" });
    await frissit();
    navigal("/rendezvenyek");
  };
  return (
    <section>
      <h1>Bejelentkezés (fejlesztői mód)</h1>
      <p className="sugo">Élesben itt az egyetemi egyszeri bejelentkezés jelenik meg. Válassz tesztfelhasználót:</p>
      <ul className="gomblista">
        {TESZTFELHASZNALOK.map(([email, nev]) => (
          <li key={email}><button type="button" onClick={() => belep(email)}>{nev}</button></li>
        ))}
      </ul>
    </section>
  );
}
