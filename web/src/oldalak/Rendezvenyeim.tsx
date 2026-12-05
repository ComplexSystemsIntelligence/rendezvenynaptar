/** A bejelentkezett munkatárs által látható rendezvények (REQ-042), állapot szerint szűrhetően.
 * Közös karbantartás (ADR-0006): bárki felvehet új rendezvényt. */
import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router";
import { adat, api, type Rendezveny } from "../api/kliens";
import { ALLAPOTNEV, AllapotCimke } from "../komponensek/Allapot";
import { megjelenit } from "../ido";

export function Rendezvenyeim() {
  const [param, setParam] = useSearchParams();
  const allapot = (param.get("allapot") ?? "") as Rendezveny["allapot"] | "";
  const [lista, setLista] = useState<Rendezveny[] | null>(null);
  useEffect(() => {
    const query = allapot ? { allapot } : {};
    api.GET("/api/rendezvenyek", { params: { query } }).then((v) => setLista(adat(v)));
  }, [allapot]);
  return (
    <section>
      <h1>Rendezvények</h1>
      <div className="eszkozsor">
        <Link className="gomb" to="/rendezvenyek/uj">Új rendezvény</Link>
        <label>
          Állapot{" "}
          <select value={allapot} onChange={(e) => setParam(e.target.value ? { allapot: e.target.value } : {}, { replace: true })}>
            <option value="">mind</option>
            {Object.entries(ALLAPOTNEV).map(([k, nev]) => <option key={k} value={k}>{nev}</option>)}
          </select>
        </label>
      </div>
      {lista === null ? <p aria-live="polite">Betöltés…</p> : lista.length === 0 ? (
        <p>Nincs megjeleníthető rendezvény.</p>
      ) : (
        <table className="tabla">
          <thead><tr><th scope="col">Cím</th><th scope="col">Kezdés</th><th scope="col">Állapot</th><th scope="col">Utoljára módosította</th></tr></thead>
          <tbody>
            {lista.map((r) => (
              <tr key={r.id}>
                <td><Link to={`/rendezvenyek/${r.id}`}>{r.cim}</Link></td>
                <td><time dateTime={r.kezdes}>{megjelenit(r.kezdes)}</time></td>
                <td><AllapotCimke allapot={r.allapot} /></td>
                <td>{r.modositotta ?? "–"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
