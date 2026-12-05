/** Kommunikációs feladatlista (REQ-030, REQ-031). */
import { useCallback, useEffect, useState } from "react";
import { adat, api, ApiHiba, type Mediaigeny } from "../api/kliens";

const ALLAPOT = { varakozik: "Várakozik", befogadva: "Befogadva", elutasitva: "Elutasítva", lezarva: "Lezárva" };
const TIPUS = { foto: "Fotós", video: "Videós", sajtokozlemeny: "Sajtóközlemény", kozossegi_media: "Közösségi média" };

export function Mediaigenyek() {
  const [lista, setLista] = useState<Mediaigeny[] | null>(null);
  const [hiba, setHiba] = useState("");
  const [indoklas, setIndoklas] = useState<Record<number, string>>({});
  const betolt = useCallback(async () => {
    try { setLista(adat(await api.GET("/api/mediaigenyek"))); } catch (e) {
      setHiba(e instanceof ApiHiba && e.problema.status === 403 ? "A feladatlistát a kommunikációs munkatársak látják." : "Hiba a betöltéskor.");
    }
  }, []);
  useEffect(() => { void betolt(); }, [betolt]);
  const muvelet = async (id: number, m: "befogadas" | "elutasitas" | "lezaras") => {
    const body = m === "elutasitas" ? { indoklas: indoklas[id] ?? "" } : undefined;
    try {
      adat(await api.POST("/api/mediaigenyek/{mediaigenyId}/{muvelet}", { params: { path: { mediaigenyId: id, muvelet: m } }, body }));
      setHiba(""); await betolt();
    } catch (e) { if (e instanceof ApiHiba) setHiba(e.problema.detail ?? e.problema.title); }
  };
  return (
    <section>
      <h1>Médiaigények</h1>
      {hiba && <p role="alert" className="hiba">{hiba}</p>}
      {lista && !lista.length && <p>Nincs feladat.</p>}
      {lista && lista.length > 0 && (
        <table className="tabla">
          <thead><tr><th scope="col">Típus</th><th scope="col">Határidő</th><th scope="col">Állapot</th><th scope="col">Művelet</th></tr></thead>
          <tbody>
            {lista.map((m) => (
              <tr key={m.id}>
                <td>{TIPUS[m.tipus]}{m.leiras ? `: ${m.leiras}` : ""} <span className="sugo">(#{m.rendezveny_id})</span></td>
                <td>{m.hatarido}</td>
                <td>{ALLAPOT[m.allapot]}{m.indoklas ? ` – ${m.indoklas}` : ""}</td>
                <td>
                  {m.allapot === "varakozik" && (
                    <>
                      <button type="button" onClick={() => muvelet(m.id, "befogadas")}>Befogadás</button>{" "}
                      <label className="rejtett" htmlFor={`ind-${m.id}`}>Az elutasítás indoklása</label>
                      <input id={`ind-${m.id}`} placeholder="indoklás" value={indoklas[m.id] ?? ""}
                        onChange={(e) => setIndoklas({ ...indoklas, [m.id]: e.target.value })} />{" "}
                      <button type="button" onClick={() => muvelet(m.id, "elutasitas")}>Elutasítás</button>
                    </>
                  )}
                  {m.allapot === "befogadva" && <button type="button" onClick={() => muvelet(m.id, "lezaras")}>Lezárás</button>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
