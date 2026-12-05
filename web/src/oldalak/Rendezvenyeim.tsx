/** A bejelentkezett felhasználó által látható rendezvények (REQ-042), szűrhetően; jóváhagyói nézet is. */
import { useEffect, useState } from "react";
import { Link } from "react-router";
import { adat, api, type Rendezveny } from "../api/kliens";
import { AllapotCimke } from "../komponensek/Allapot";
import { useAzonositas } from "../azonositas";
import { megjelenit } from "../ido";

export function Rendezvenyeim({ jovahagyoi = false }: { jovahagyoi?: boolean }) {
  const { van } = useAzonositas();
  const [lista, setLista] = useState<Rendezveny[] | null>(null);
  useEffect(() => {
    const query = jovahagyoi ? { allapot: "bekuldott" as const } : {};
    api.GET("/api/rendezvenyek", { params: { query } }).then((v) => setLista(adat(v)));
  }, [jovahagyoi]);
  // A jóváhagyói nézet csak azokat mutatja, amelyekről a felhasználó dönthet (REQ-025)
  const sorok = (lista ?? []).filter((r) => !jovahagyoi || van("jovahagyo", r.egyseg_id));
  return (
    <section>
      <h1>{jovahagyoi ? "Jóváhagyásra váró rendezvények" : "Rendezvények"}</h1>
      {!jovahagyoi && van("szervezo") && <p><Link className="gomb" to="/rendezvenyek/uj">Új rendezvény</Link></p>}
      {lista === null ? <p aria-live="polite">Betöltés…</p> : sorok.length === 0 ? (
        <p>{jovahagyoi ? "Nincs jóváhagyásra váró rendezvény." : "Nincs megjeleníthető rendezvény."}</p>
      ) : (
        <table className="tabla">
          <thead><tr><th scope="col">Cím</th><th scope="col">Kezdés</th><th scope="col">Állapot</th></tr></thead>
          <tbody>
            {sorok.map((r) => (
              <tr key={r.id}>
                <td><Link to={`/rendezvenyek/${r.id}`}>{r.cim}</Link></td>
                <td><time dateTime={r.kezdes}>{megjelenit(r.kezdes)}</time></td>
                <td><AllapotCimke allapot={r.allapot} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
