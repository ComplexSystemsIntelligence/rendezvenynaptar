/** Rendezvény adatlapja: adatok, igények, háttérdokumentumok, napló és műveletek (REQ-010…027, REQ-201…208).
 * Közös karbantartás (ADR-0006): minden művelet minden bejelentkezett munkatársé, aki a rendezvényt látja;
 * az átláthatóságot a mindenki számára látható napló adja. */
import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Link, useLocation, useParams } from "react-router";
import { adat, api, ApiHiba, mezoHibak, type Dokumentum, type Rendezveny as R, type Sema } from "../api/kliens";
import { ALLAPOTNEV, AllapotCimke } from "../komponensek/Allapot";
import { Mezo } from "../komponensek/Mezo";
import { megjelenit, oraPerc } from "../ido";

type Muvelet = "kozzetetel" | "visszavonas";
const MUVELETNEV: Record<Muvelet, string> = { kozzetetel: "Közzététel", visszavonas: "Közzététel visszavonása" };
const IGENYTIPUS = { helyszin: "Helyszín", technika: "Technika", ellatas: "Ellátás", egyeb: "Egyéb" };
const MEDIATIPUS = { foto: "Fotós", video: "Videós", sajtokozlemeny: "Sajtóközlemény", kozossegi_media: "Közösségi média" };
const MEZONEV: Record<string, string> = {
  cim: "cím", leiras: "leírás", kezdes: "kezdés", befejezes: "befejezés", helyszin: "helyszín", egyseg_id: "egység",
  tema_idk: "témák", campus_idk: "campusok", lathatosag: "láthatóság", kiemelt: "kiemelt", megjegyzes: "megjegyzés",
  felelosok: "felelősök", dokumentumok: "dokumentumok",
};

export function Rendezveny() {
  const id = Number(useParams().id);
  const { state } = useLocation() as { state?: { figyelmeztetesek?: string[] } };
  const [r, setR] = useState<R | null>(null);
  const [uzenet, setUzenet] = useState("");
  const [hiba, setHiba] = useState("");
  const [naplo, setNaplo] = useState<Sema<"NaploBejegyzes">[] | null>(null);
  const ut = { params: { path: { rendezvenyId: id } } };

  const betolt = useCallback(async () => {
    try {
      setR(adat(await api.GET("/api/rendezvenyek/{rendezvenyId}", { params: { path: { rendezvenyId: id } } })));
      setNaplo(null);
    } catch {
      setHiba("Nincs ilyen rendezvény, vagy nem látható.");
    }
  }, [id]);
  useEffect(() => { void betolt(); }, [betolt]);

  if (hiba && !r) return <p role="alert">{hiba}</p>;
  if (!r) return <p aria-live="polite">Betöltés…</p>;

  const aktiv = r.allapot !== "lemondott";
  const muveletek: Muvelet[] = r.allapot === "piszkozat" ? ["kozzetetel"] : r.allapot === "kozzetett" ? ["visszavonas"] : [];

  const vegrehajt = async (m: Muvelet | "lemondas") => {
    setHiba("");
    try {
      const uj = adat(await api.POST(`/api/rendezvenyek/{rendezvenyId}/${m}`, ut));
      setR(uj);
      setNaplo(null);
      setUzenet(`Az új állapot: ${ALLAPOTNEV[uj.allapot]}.`);
    } catch (e) {
      if (e instanceof ApiHiba) setHiba(e.problema.detail ?? e.problema.title);
      throw e;
    }
  };

  return (
    <article>
      <p><Link to="/rendezvenyek">‹ Rendezvények</Link></p>
      <h1>{r.cim} <AllapotCimke allapot={r.allapot} /></h1>
      <div aria-live="polite" className="visszajelzes">{uzenet}</div>
      {hiba && <p role="alert" className="hiba">{hiba}</p>}
      {(state?.figyelmeztetesek ?? r.figyelmeztetesek).map((f) => (
        <p key={f} className="figyelmeztetes" role="status">{f}</p>
      ))}
      <dl className="adatlap">
        <dt>Időpont</dt><dd><time dateTime={r.kezdes}>{megjelenit(r.kezdes)}</time> – <time dateTime={r.befejezes}>{oraPerc(r.befejezes)}</time></dd>
        <dt>Helyszín</dt><dd>{r.helyszin} ({r.campusok.map((c) => c.nev).join(", ")})</dd>
        <dt>Témák</dt><dd>{r.temak.map((t) => t.nev).join(", ")}</dd>
        <dt>Láthatóság</dt><dd>{{ nyilvanos: "nyilvános", egyetemi: "egyetemi", egysegen_beluli: "egységen belüli" }[r.lathatosag]}{r.kiemelt && ", kiemelt"}</dd>
        <dt>Felelősök</dt><dd>{r.felelosok.map((f) => `${f.nev} (${f.email})`).join(", ")}</dd>
        {r.leiras && <><dt>Leírás</dt><dd>{r.leiras}</dd></>}
        {r.megjegyzes && <><dt>Belső megjegyzés</dt><dd>{r.megjegyzes}</dd></>}
        {r.kozzetette && <><dt>Közzétette</dt><dd>{r.kozzetette}{r.kozzeteve && `, ${megjelenit(r.kozzeteve)}`}</dd></>}
        {r.modositotta && <><dt>Utoljára módosította</dt><dd>{r.modositotta}{r.modositva && `, ${megjelenit(r.modositva)}`}</dd></>}
      </dl>

      <div className="muveletek">
        {aktiv && <Link className="gomb" to={`/rendezvenyek/${r.id}/szerkesztes`}>Szerkesztés</Link>}
        {muveletek.map((m) => (
          <button key={m} type="button" className={m === "kozzetetel" ? "elsodleges" : ""} onClick={() => vegrehajt(m).catch(() => {})}>
            {MUVELETNEV[m]}
          </button>
        ))}
      </div>
      {r.allapot === "piszkozat" && r.lathatosag === "nyilvanos" && (
        <p className="sugo">A közzététel után a rendezvény azonnal megjelenik a nyilvános naptárban; jóváhagyásra nincs szükség.</p>
      )}
      {aktiv && <Lemondas onLemond={() => vegrehajt("lemondas")} />}

      <h2>Szervezési igények</h2>
      {r.igenyek.length ? (
        <ul>{r.igenyek.map((i) => <li key={i.id}>{IGENYTIPUS[i.tipus]}: {i.leiras} – felelős: {i.felelos_nev}, határidő: {i.hatarido}</li>)}</ul>
      ) : <p>Nincs szervezési igény.</p>}
      {aktiv && <IgenyUrlap rendezvenyId={r.id} onKesz={betolt} />}

      <h2>Médiaigények</h2>
      {r.mediaigenyek.length ? (
        <ul>{r.mediaigenyek.map((m) => <li key={m.id}>{MEDIATIPUS[m.tipus]}{m.leiras ? `: ${m.leiras}` : ""} – határidő: {m.hatarido}</li>)}</ul>
      ) : <p>Nincs médiaigény.</p>}
      {aktiv && <MediaigenyUrlap rendezvenyId={r.id} onKesz={betolt} />}

      <h2>Háttérdokumentumok</h2>
      <p className="sugo">Csak a bejelentkezett munkatársak látják; a nyilvános naptárban nem jelennek meg.</p>
      <Dokumentumok lista={r.dokumentumok} rendezvenyId={r.id} aktiv={aktiv} onKesz={betolt} />

      <h2>Napló</h2>
      {naplo === null ? (
        <button type="button" onClick={async () => setNaplo(adat(await api.GET("/api/rendezvenyek/{rendezvenyId}/naplo", ut)))}>Napló megjelenítése</button>
      ) : naplo.length === 0 ? <p>Még nincs bejegyzés.</p> : (
        <ol>{naplo.map((n, i) => <li key={i}>{megjelenit(n.idopont)}: {n.felhasznalo} – {naploSzoveg(n)}</li>)}</ol>
      )}
    </article>
  );
}

/** Állapotváltás („Piszkozat → Közzétéve”) vagy módosítás („módosította: helyszín, témák”). */
function naploSzoveg(n: Sema<"NaploBejegyzes">): string {
  const megj = n.megjegyzes ? ` („${n.megjegyzes}”)` : "";
  if (n.regi_allapot !== n.uj_allapot) return `${ALLAPOTNEV[n.regi_allapot]} → ${ALLAPOTNEV[n.uj_allapot]}${megj}`;
  return `módosította: ${(n.mezok ?? []).map((m) => MEZONEV[m] ?? m).join(", ")}${megj}`;
}

const MERET = (b: number) => (b < 1024 * 1024 ? `${Math.max(1, Math.round(b / 1024))} kB` : `${(b / 1024 / 1024).toFixed(1).replace(".", ",")} MB`);

/** REQ-207: feltöltés, letöltés (mellékletként), törlés. A szerver ellenőrzi a típust és a méretet. */
function Dokumentumok({ lista, rendezvenyId, aktiv, onKesz }: {
  lista: Dokumentum[]; rendezvenyId: number; aktiv: boolean; onKesz: () => Promise<void>;
}) {
  const [fajl, setFajl] = useState<File | null>(null);
  const [hiba, setHiba] = useState("");
  const [kuld, setKuld] = useState(false);
  const feltolt = async (e: FormEvent) => {
    e.preventDefault();
    if (!fajl) return setHiba("Válassz ki egy fájlt.");
    setKuld(true);
    try {
      adat(await api.POST("/api/rendezvenyek/{rendezvenyId}/dokumentumok", {
        params: { path: { rendezvenyId } },
        body: { fajl: fajl as unknown as string },
        bodySerializer: () => { const fd = new FormData(); fd.append("fajl", fajl, fajl.name); return fd; },
      }));
      setFajl(null); setHiba(""); (e.target as HTMLFormElement).reset(); await onKesz();
    } catch (h) {
      if (h instanceof ApiHiba) setHiba(mezoHibak(h.problema).fajl ?? h.problema.detail ?? h.problema.title);
    } finally { setKuld(false); }
  };
  const torol = async (d: Dokumentum) => {
    adat(await api.DELETE("/api/dokumentumok/{dokumentumId}", { params: { path: { dokumentumId: d.id } } }));
    await onKesz();
  };
  return (
    <>
      {lista.length ? (
        <ul className="dokumentumok">
          {lista.map((d) => (
            <li key={d.id}>
              <a href={`/api/dokumentumok/${d.id}`} download={d.fajlnev}>{d.fajlnev}</a>{" "}
              <span className="sugo">({MERET(d.meret)}; feltöltötte {d.feltoltotte}, {megjelenit(d.feltoltve)})</span>{" "}
              <button type="button" className="kicsi" aria-label={`${d.fajlnev} törlése`} onClick={() => torol(d).catch(() => {})}>Törlés</button>
            </li>
          ))}
        </ul>
      ) : <p>Nincs háttérdokumentum.</p>}
      {aktiv && (
        <form onSubmit={feltolt} noValidate className="panel" aria-label="Háttérdokumentum feltöltése">
          <Mezo cimke="Fájl" type="file" hiba={hiba} accept=".pdf,.docx,.xlsx,.pptx,.png,.jpg,.jpeg"
            sugo="PDF, Word, Excel, PowerPoint, PNG vagy JPEG, legfeljebb 20 MB"
            onChange={(e) => setFajl((e.target as HTMLInputElement).files?.[0] ?? null)} />
          <button type="submit" disabled={kuld}>{kuld ? "Feltöltés…" : "Feltöltés"}</button>
        </form>
      )}
    </>
  );
}

/** Lemondás kétlépcsős megerősítéssel – böngészőpárbeszédablak nélkül, akadálymentesen. */
function Lemondas({ onLemond }: { onLemond: () => Promise<void> }) {
  const [biztos, setBiztos] = useState(false);
  return biztos ? (
    <p className="panel" role="group" aria-label="Lemondás megerősítése">
      A lemondott rendezvény a nyilvános naptárban „Elmarad” jelöléssel marad, és nem állítható vissza.{" "}
      <button type="button" className="veszely" onClick={() => onLemond().catch(() => {})}>Igen, lemondom</button>{" "}
      <button type="button" onClick={() => setBiztos(false)}>Mégse</button>
    </p>
  ) : <button type="button" onClick={() => setBiztos(true)}>Lemondás…</button>;
}

function IgenyUrlap({ rendezvenyId, onKesz }: { rendezvenyId: number; onKesz: () => Promise<void> }) {
  const [a, setA] = useState({ tipus: "helyszin" as Sema<"IgenyTipus">, leiras: "", felelos_nev: "", hatarido: "" });
  const [hibak, setHibak] = useState<Record<string, string>>({});
  const kuld = async (e: FormEvent) => {
    e.preventDefault();
    try {
      adat(await api.POST("/api/rendezvenyek/{rendezvenyId}/igenyek", { params: { path: { rendezvenyId } }, body: a }));
      setA({ ...a, leiras: "", felelos_nev: "", hatarido: "" }); setHibak({}); await onKesz();
    } catch (h) { if (h instanceof ApiHiba) setHibak(mezoHibak(h.problema)); }
  };
  return (
    <form onSubmit={kuld} noValidate className="panel" aria-label="Új szervezési igény">
      <Mezo cimke="Típus" value={a.tipus} onChange={(e) => setA({ ...a, tipus: e.target.value as Sema<"IgenyTipus"> })}>
        {Object.entries(IGENYTIPUS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
      </Mezo>
      <Mezo cimke="Mire van szükség?" required value={a.leiras} hiba={hibak.leiras} onChange={(e) => setA({ ...a, leiras: e.target.value })} />
      <div className="ketoszlop">
        <Mezo cimke="Felelős" required value={a.felelos_nev} hiba={hibak.felelos_nev} onChange={(e) => setA({ ...a, felelos_nev: e.target.value })} />
        <Mezo cimke="Határidő" type="date" required value={a.hatarido} hiba={hibak.hatarido} onChange={(e) => setA({ ...a, hatarido: e.target.value })} />
      </div>
      <button type="submit">Igény felvétele</button>
    </form>
  );
}

function MediaigenyUrlap({ rendezvenyId, onKesz }: { rendezvenyId: number; onKesz: () => Promise<void> }) {
  const [a, setA] = useState({ tipus: "foto" as Sema<"MediaTipus">, leiras: "", hatarido: "" });
  const [hibak, setHibak] = useState<Record<string, string>>({});
  const kuld = async (e: FormEvent) => {
    e.preventDefault();
    try {
      const body = { tipus: a.tipus, hatarido: a.hatarido, ...(a.leiras ? { leiras: a.leiras } : {}) };
      adat(await api.POST("/api/rendezvenyek/{rendezvenyId}/mediaigenyek", { params: { path: { rendezvenyId } }, body }));
      setA({ ...a, leiras: "", hatarido: "" }); setHibak({}); await onKesz();
    } catch (h) { if (h instanceof ApiHiba) setHibak(mezoHibak(h.problema)); }
  };
  return (
    <form onSubmit={kuld} noValidate className="panel" aria-label="Új médiaigény">
      <Mezo cimke="Típus" value={a.tipus} onChange={(e) => setA({ ...a, tipus: e.target.value as Sema<"MediaTipus"> })}>
        {Object.entries(MEDIATIPUS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
      </Mezo>
      <Mezo cimke="Leírás" value={a.leiras} onChange={(e) => setA({ ...a, leiras: e.target.value })} />
      <Mezo cimke="Kívánt határidő" type="date" required value={a.hatarido} hiba={hibak.hatarido} onChange={(e) => setA({ ...a, hatarido: e.target.value })} />
      <button type="submit">Médiaigény felvétele</button>
    </form>
  );
}
