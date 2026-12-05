import { useEffect, useRef } from "react";

const MEZONEVEK: Record<string, string> = {
  cim: "Cím", kezdes: "Kezdés", befejezes: "Befejezés", helyszin: "Helyszín", egyseg_id: "Szervező egység", tema_idk: "Téma", campus_idk: "Campus",
  lathatosag: "Láthatóság", felelosok: "Felelősök", leiras: "Leírás", megjegyzes: "Belső megjegyzés", fajl: "Fájl",
};

/** A beküldés után a hibák összegzése kap fókuszt, így a képernyőolvasó is azonnal felolvassa (WCAG 3.3.1). */
export function HibaOsszegzo({ cim, hibak }: { cim: string; hibak: Record<string, string> }) {
  const ref = useRef<HTMLDivElement>(null);
  const tetelek = Object.entries(hibak);
  useEffect(() => {
    if (tetelek.length || cim) ref.current?.focus();
  }, [cim, tetelek.length]);
  if (!cim && !tetelek.length) return null;
  return (
    <div ref={ref} role="alert" tabIndex={-1} className="hibaosszegzo">
      <p><strong>{cim || "A rendezvény nem menthető."}</strong></p>
      {tetelek.length > 0 && (
        <ul>
          {tetelek.map(([mezo, uzenet]) => (
            <li key={mezo}>{MEZONEVEK[mezo] ?? mezo}: {uzenet}</li>
          ))}
        </ul>
      )}
    </div>
  );
}
