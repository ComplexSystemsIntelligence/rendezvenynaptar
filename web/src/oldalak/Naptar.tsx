/** Nyilvános naptár: lista- és havi nézet, szűrés szervezeti egységre, témára és campusra
 * (REQ-040…043, REQ-027, REQ-206). */
import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router";
import { adat, api, type Cimke, type NyilvanosRendezveny } from "../api/kliens";
import { budapestiIso, megjelenit, napKulcs, oraPerc } from "../ido";

const HONAPOK = ["január", "február", "március", "április", "május", "június", "július", "augusztus",
  "szeptember", "október", "november", "december"];
const NAPOK = ["hétfő", "kedd", "szerda", "csütörtök", "péntek", "szombat", "vasárnap"];

function honapHatarok(ev: number, ho: number) {
  const k = (e: number, h: number) => budapestiIso(`${e}-${String(h + 1).padStart(2, "0")}-01T00:00`);
  return { tol: k(ev, ho), ig: ho === 11 ? k(ev + 1, 0) : k(ev, ho + 1) };
}

export function Naptar({ ma = new Date() }: { ma?: Date }) {
  const [param, setParam] = useSearchParams();
  const nezet = param.get("nezet") === "havi" ? "havi" : "lista";
  const egyseg = param.get("egyseg") ?? "";
  const tema = param.get("tema") ?? "";
  const campus = param.get("campus") ?? "";
  const [temak, setTemak] = useState<Cimke[]>([]);
  const [campusok, setCampusok] = useState<Cimke[]>([]);
  const [ev, setEv] = useState(ma.getFullYear());
  const [ho, setHo] = useState(ma.getMonth());
  const [esemenyek, setEsemenyek] = useState<NyilvanosRendezveny[] | null>(null);
  const [hiba, setHiba] = useState("");

  useEffect(() => {
    const { tol, ig } = honapHatarok(ev, ho);
    const query = nezet === "havi" ? { tol, ig } : {};
    api.GET("/api/public/events", { params: { query } })
      .then((v) => setEsemenyek(adat(v)))
      .catch(() => setHiba("A naptár most nem tölthető be. Próbáld újra később."));
  }, [ev, ho, nezet]);
  useEffect(() => {
    api.GET("/api/public/temak").then((v) => setTemak(adat(v))).catch(() => undefined);
    api.GET("/api/public/campusok").then((v) => setCampusok(adat(v))).catch(() => undefined);
  }, []);

  const egysegek = useMemo(() => {
    const m = new Map<number, string>();
    esemenyek?.forEach((e) => m.set(e.egyseg.id, e.egyseg.nev));
    return [...m].sort((a, b) => a[1].localeCompare(b[1], "hu"));
  }, [esemenyek]);
  const van = (lista: Cimke[], id: string) => !id || lista.some((c) => String(c.id) === id);
  const lathato = (esemenyek ?? []).filter(
    (e) => (!egyseg || String(e.egyseg.id) === egyseg) && van(e.temak, tema) && van(e.campusok, campus),
  );

  const beallit = (kulcs: string, ertek: string) => {
    const uj = new URLSearchParams(param);
    if (ertek) uj.set(kulcs, ertek); else uj.delete(kulcs);
    setParam(uj, { replace: true });
  };
  const lapoz = (d: number) => {
    const uj = ho + d;
    setEv(ev + Math.floor(uj / 12));
    setHo(((uj % 12) + 12) % 12);
  };

  return (
    <section aria-labelledby="naptar-cim">
      <h1 id="naptar-cim">Egyetemi rendezvények</h1>
      <div className="eszkozsor">
        <div role="group" aria-label="Nézet">
          <button type="button" aria-pressed={nezet === "lista"} onClick={() => beallit("nezet", "")}>Lista</button>
          <button type="button" aria-pressed={nezet === "havi"} onClick={() => beallit("nezet", "havi")}>Havi nézet</button>
        </div>
        <span className="szuro">
          <label htmlFor="szuro-egyseg">Szervezeti egység</label>{" "}
          <select id="szuro-egyseg" value={egyseg} onChange={(e) => beallit("egyseg", e.target.value)}>
            <option value="">mind</option>
            {egysegek.map(([id, nev]) => <option key={id} value={id}>{nev}</option>)}
          </select>
        </span>
        <span className="szuro">
          <label htmlFor="szuro-tema">Téma</label>{" "}
          <select id="szuro-tema" value={tema} onChange={(e) => beallit("tema", e.target.value)}>
            <option value="">mind</option>
            {temak.map((t) => <option key={t.id} value={t.id}>{t.nev}</option>)}
          </select>
        </span>
        <span className="szuro">
          <label htmlFor="szuro-campus">Campus</label>{" "}
          <select id="szuro-campus" value={campus} onChange={(e) => beallit("campus", e.target.value)}>
            <option value="">mind</option>
            {campusok.map((c) => <option key={c.id} value={c.id}>{c.nev}</option>)}
          </select>
        </span>
      </div>
      {hiba && <p role="alert" className="hiba">{hiba}</p>}
      {esemenyek === null && !hiba && <p aria-live="polite">Betöltés…</p>}
      {esemenyek && nezet === "lista" && <Lista esemenyek={lathato} />}
      {esemenyek && nezet === "havi" && (
        <>
          <div className="honaplapozo">
            <button type="button" onClick={() => lapoz(-1)}>‹ Előző hónap</button>
            <h2 aria-live="polite">{ev}. {HONAPOK[ho]}</h2>
            <button type="button" onClick={() => lapoz(1)}>Következő hónap ›</button>
          </div>
          <HaviNezet ev={ev} ho={ho} esemenyek={lathato} />
        </>
      )}
    </section>
  );
}

function EsemenyCim({ e }: { e: NyilvanosRendezveny }) {
  return e.elmarad ? (
    <><del>{e.cim}</del> <strong className="elmarad">Elmarad</strong></>
  ) : (
    <>{e.cim}</>
  );
}

function Lista({ esemenyek }: { esemenyek: NyilvanosRendezveny[] }) {
  if (!esemenyek.length) return <p>A kiválasztott időszakban nincs nyilvános rendezvény.</p>;
  return (
    <ul className="esemenylista">
      {esemenyek.map((e) => (
        <li key={e.id}>
          <article aria-labelledby={`e-${e.id}`}>
            <h3 id={`e-${e.id}`}><EsemenyCim e={e} /></h3>
            <p><time dateTime={e.kezdes}>{megjelenit(e.kezdes)}</time> – <time dateTime={e.befejezes}>{oraPerc(e.befejezes)}</time></p>
            <p>{e.helyszin} ({e.campusok.map((c) => c.nev).join(", ")}) · {e.egyseg.nev}</p>
            <p className="cimkek">{e.temak.map((t) => t.nev).join(" · ")}</p>
            {e.leiras && <p>{e.leiras}</p>}
          </article>
        </li>
      ))}
    </ul>
  );
}

function HaviNezet({ ev, ho, esemenyek }: { ev: number; ho: number; esemenyek: NyilvanosRendezveny[] }) {
  const napok = new Date(Date.UTC(ev, ho + 1, 0)).getUTCDate();
  const elso = (new Date(Date.UTC(ev, ho, 1)).getUTCDay() + 6) % 7; // hétfő = 0
  const naponkent = new Map<string, NyilvanosRendezveny[]>();
  esemenyek.forEach((e) => naponkent.set(napKulcs(e.kezdes), [...(naponkent.get(napKulcs(e.kezdes)) ?? []), e]));
  const cellak: (number | null)[] = [...Array(elso).fill(null), ...Array.from({ length: napok }, (_, i) => i + 1)];
  while (cellak.length % 7) cellak.push(null);
  const hetek = Array.from({ length: cellak.length / 7 }, (_, i) => cellak.slice(i * 7, i * 7 + 7));
  return (
    <table className="havinezet">
      <caption className="rejtett">{ev}. {HONAPOK[ho]} rendezvényei</caption>
      <thead><tr>{NAPOK.map((n) => <th key={n} scope="col" abbr={n}>{n.slice(0, 3)}</th>)}</tr></thead>
      <tbody>
        {hetek.map((het, i) => (
          <tr key={i}>
            {het.map((nap, j) => {
              const kulcs = nap ? `${ev}-${String(ho + 1).padStart(2, "0")}-${String(nap).padStart(2, "0")}` : "";
              const lista = nap ? naponkent.get(kulcs) ?? [] : [];
              return (
                <td key={j} className={nap ? "" : "ures"}>
                  {nap && <span className="napszam">{nap}</span>}
                  {lista.map((e) => (
                    <p key={e.id} className="cellaesemeny">
                      <time dateTime={e.kezdes}>{oraPerc(e.kezdes)}</time> <EsemenyCim e={e} />
                    </p>
                  ))}
                </td>
              );
            })}
          </tr>
        ))}
      </tbody>
    </table>
  );
}
