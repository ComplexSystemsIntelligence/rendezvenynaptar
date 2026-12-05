/** Rendezvény adatlapja: adatok, igények, és az állapottól és szerepkörtől függő műveletek (REQ-010…027). */
import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Link, useLocation, useParams } from "react-router";
import { adat, api, ApiHiba, mezoHibak, type Rendezveny as R, type Sema } from "../api/kliens";
import { ALLAPOTNEV, AllapotCimke } from "../komponensek/Allapot";
import { Mezo } from "../komponensek/Mezo";
import { useAzonositas } from "../azonositas";
import { megjelenit, oraPerc } from "../ido";

type Muvelet = "bekuldes" | "visszavonas" | "jovahagyas" | "lemondas";
const MUVELETNEV: Record<Muvelet, string> = {
  bekuldes: "Beküldés jóváhagyásra", visszavonas: "Beküldés visszavonása", jovahagyas: "Jóváhagyás", lemondas: "Lemondás",
};
const IGENYTIPUS = { helyszin: "Helyszín", technika: "Technika", ellatas: "Ellátás", egyeb: "Egyéb" };
const MEDIATIPUS = { foto: "Fotós", video: "Videós", sajtokozlemeny: "Sajtóközlemény", kozossegi_media: "Közösségi média" };

export function Rendezveny() {
  const id = Number(useParams().id);
  const { state } = useLocation() as { state?: { figyelmeztetesek?: string[] } };
  const { van } = useAzonositas();
  const [r, setR] = useState<R | null>(null);
  const [uzenet, setUzenet] = useState("");
  const [hiba, setHiba] = useState("");
  const [naplo, setNaplo] = useState<Sema<"NaploBejegyzes">[] | null>(null);
  const ut = { params: { path: { rendezvenyId: id } } };

  const betolt = useCallback(async () => {
    try {
      setR(adat(await api.GET("/api/rendezvenyek/{rendezvenyId}", { params: { path: { rendezvenyId: id } } })));
    } catch {
      setHiba("Nincs ilyen rendezvény, vagy nem látható.");
    }
  }, [id]);
  useEffect(() => { void betolt(); }, [betolt]);

  if (hiba && !r) return <p role="alert">{hiba}</p>;
  if (!r) return <p aria-live="polite">Betöltés…</p>;

  const szervezo = van("szervezo", r.egyseg_id);
  const jovahagyo = van("jovahagyo", r.egyseg_id);
  const szerkesztheto = szervezo && (r.allapot === "piszkozat" || r.allapot === "visszakuldott");
  const muveletek: Muvelet[] = [];
  if (szerkesztheto) muveletek.push("bekuldes");
  if (szervezo && r.allapot === "bekuldott") muveletek.push("visszavonas");
  if (jovahagyo && r.allapot === "bekuldott") muveletek.push("jovahagyas");

  const vegrehajt = async (m: Muvelet | "visszakuldes", torzs?: { indoklas: string }) => {
    setHiba("");
    const v = m === "visszakuldes"
      ? await api.POST("/api/rendezvenyek/{rendezvenyId}/visszakuldes", { ...ut, body: torzs! })
      : await api.POST(`/api/rendezvenyek/{rendezvenyId}/${m}`, ut);
    try {
      const uj = adat(v);
      setR(uj);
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
      {r.visszakuldes_indoklasa && <p className="figyelmeztetes"><strong>A jóváhagyó indoklása:</strong> {r.visszakuldes_indoklasa}</p>}
      <dl className="adatlap">
        <dt>Időpont</dt><dd><time dateTime={r.kezdes}>{megjelenit(r.kezdes)}</time> – <time dateTime={r.befejezes}>{oraPerc(r.befejezes)}</time></dd>
        <dt>Helyszín</dt><dd>{r.helyszin}</dd>
        <dt>Láthatóság</dt><dd>{{ nyilvanos: "nyilvános", egyetemi: "egyetemi", egysegen_beluli: "egységen belüli" }[r.lathatosag]}{r.kiemelt && ", kiemelt"}</dd>
        <dt>Felelősök</dt><dd>{r.felelosok.map((f) => `${f.nev} (${f.email})`).join(", ")}</dd>
        {r.leiras && <><dt>Leírás</dt><dd>{r.leiras}</dd></>}
        {r.megjegyzes && <><dt>Megjegyzés</dt><dd>{r.megjegyzes}</dd></>}
        {r.jovahagyta && <><dt>Jóváhagyta</dt><dd>{r.jovahagyta}, {megjelenit(r.jovahagyva!)}</dd></>}
      </dl>

      <div className="muveletek">
        {szerkesztheto && <Link className="gomb" to={`/rendezvenyek/${r.id}/szerkesztes`}>Szerkesztés</Link>}
        {muveletek.map((m) => (
          <button key={m} type="button" className={m === "jovahagyas" ? "elsodleges" : ""} onClick={() => vegrehajt(m).catch(() => {})}>
            {MUVELETNEV[m]}
          </button>
        ))}
      </div>
      {jovahagyo && r.allapot === "bekuldott" && <Visszakuldes onKuld={(indoklas) => vegrehajt("visszakuldes", { indoklas })} />}
      {(szervezo || jovahagyo) && r.allapot !== "lemondott" && <Lemondas onLemond={() => vegrehajt("lemondas")} />}

      <h2>Szervezési igények</h2>
      {r.igenyek.length ? (
        <ul>{r.igenyek.map((i) => <li key={i.id}>{IGENYTIPUS[i.tipus]}: {i.leiras} – felelős: {i.felelos_nev}, határidő: {i.hatarido}</li>)}</ul>
      ) : <p>Nincs szervezési igény.</p>}
      {szerkesztheto && <IgenyUrlap rendezvenyId={r.id} onKesz={betolt} />}

      <h2>Médiaigények</h2>
      {r.mediaigenyek.length ? (
        <ul>{r.mediaigenyek.map((m) => <li key={m.id}>{MEDIATIPUS[m.tipus]}{m.leiras ? `: ${m.leiras}` : ""} – határidő: {m.hatarido}</li>)}</ul>
      ) : <p>Nincs médiaigény.</p>}
      {szerkesztheto && <MediaigenyUrlap rendezvenyId={r.id} onKesz={betolt} />}

      {jovahagyo && (
        <>
          <h2>Állapotnapló</h2>
          {naplo === null ? (
            <button type="button" onClick={async () => setNaplo(adat(await api.GET("/api/rendezvenyek/{rendezvenyId}/naplo", ut)))}>Napló megjelenítése</button>
          ) : (
            <ol>{naplo.map((n, i) => <li key={i}>{megjelenit(n.idopont)}: {n.felhasznalo} – {ALLAPOTNEV[n.regi_allapot]} → {ALLAPOTNEV[n.uj_allapot]}{n.megjegyzes ? ` („${n.megjegyzes}”)` : ""}</li>)}</ol>
          )}
        </>
      )}
    </article>
  );
}

/** REQ-024: indoklás nélkül nem küldhető vissza – a felület is jelzi, a szerver is ellenőrzi. */
export function Visszakuldes({ onKuld }: { onKuld: (indoklas: string) => Promise<void> }) {
  const [nyitva, setNyitva] = useState(false);
  const [indoklas, setIndoklas] = useState("");
  const [hiba, setHiba] = useState("");
  if (!nyitva) return <button type="button" onClick={() => setNyitva(true)}>Visszaküldés…</button>;
  const kuld = async (e: FormEvent) => {
    e.preventDefault();
    if (indoklas.trim().length < 3) return setHiba("A visszaküldéshez indoklás kell (legalább 3 karakter).");
    try { await onKuld(indoklas.trim()); setNyitva(false); } catch (h) {
      if (h instanceof ApiHiba) setHiba(mezoHibak(h.problema).indoklas ?? h.problema.title);
    }
  };
  return (
    <form onSubmit={kuld} noValidate className="panel">
      <Mezo cimke="A visszaküldés indoklása" tobbsoros required value={indoklas} hiba={hiba}
        sugo="A szervező ezt látja és ebből javít." onChange={(e) => setIndoklas(e.target.value)} />
      <button type="submit">Visszaküldés a szervezőnek</button>{" "}
      <button type="button" onClick={() => setNyitva(false)}>Mégse</button>
    </form>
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
