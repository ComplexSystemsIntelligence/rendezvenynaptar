import { useEffect, useState } from "react";

/** REQ-402: hálózat nélkül szöveges jelzés (nem csak szín), felolvasó számára is (role="status"). */
export function HalozatJelzo() {
  const [online, setOnline] = useState(() => navigator.onLine);
  useEffect(() => {
    const be = () => setOnline(true);
    const ki = () => setOnline(false);
    window.addEventListener("online", be);
    window.addEventListener("offline", ki);
    return () => {
      window.removeEventListener("online", be);
      window.removeEventListener("offline", ki);
    };
  }, []);
  return (
    <div role="status" className="halozat">
      {online ? null : "Nincs hálózati kapcsolat – a legutóbb betöltött nyilvános rendezvényeket látod."}
    </div>
  );
}
