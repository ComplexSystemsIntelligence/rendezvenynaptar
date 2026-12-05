/** Rendezvény létrehozása és szerkesztése (REQ-001…004, REQ-201, REQ-202, REQ-204, REQ-205).
 * Közös karbantartás: bármely munkatárs, bármely egység nevében. A szerver hibái mezőnként jelennek meg (REQ-002). */
import { useEffect, useState, type FormEvent } from "react";
import { useNavigate, useParams } from "react-router";
import { adat, api, ApiHiba, mezoHibak, type Cimke, type Rendezveny, type Sema } from "../api/kliens";
import { HibaOsszegzo } from "../komponensek/HibaOsszegzo";
import { Mezo } from "../komponensek/Mezo";
import { budapestiIso, falidoMezo } from "../ido";

type Felelos = Sema<"Felelos">;
interface Urlap {
  cim: string; leiras: string; kezdes: string; befejezes: string; helyszin: string; egyseg_id: string;
  tema_idk: number[]; campus_idk: number[]; lathatosag: Rendezveny["lathatosag"]; kiemelt: boolean; megjegyzes: string; felelosok: Felelos[];
}
const URES: Urlap = {
  cim: "", leiras: "", kezdes: "", befejezes: "", helyszin: "", egyseg_id: "", tema_idk: [], campus_idk: [], lathatosag: "nyilvanos",
  kiemelt: false, megjegyzes: "", felelosok: [{ nev: "", email: "" }],
};

/** Ugyanaz a szabály, mint a szerveren (REQ-002, REQ-003) – a szerver akkor is ellenőriz, ha ez átcsúszik. */
export function ellenoriz(u: Urlap): Record<string, string> {
  const h: Record<string, string> = {};
  for (const m of ["cim", "kezdes", "befejezes", "helyszin", "egyseg_id"] as const) if (!u[m].trim()) h[m] = "kötelező mező";
  if (!u.tema_idk.length) h.tema_idk = "legalább egy témát válassz";
  if (!u.campus_idk.length) h.campus_idk = "legalább egy campust válassz";
  if (!u.felelosok.some((f) => f.nev.trim() && f.email.trim())) h.felelosok = "legalább egy felelős kell névvel és e-mail-címmel";
  if (u.kezdes && u.befejezes && u.befejezes <= u.kezdes) h.befejezes = "a befejezésnek később kell lennie a kezdésnél";
  return h;
}

export function RendezvenyUrlap() {
  const { id } = useParams();
  const navigal = useNavigate();
  const [u, setU] = useState<Urlap>(URES);
  const [egysegek, setEgysegek] = useState<Sema<"Egyseg">[]>([]);
  const [temak, setTemak] = useState<Cimke[]>([]);
  const [campusok, setCampusok] = useState<Cimke[]>([]);
  const [hibak, setHibak] = useState<Record<string, string>>({});
  const [cim, setCim] = useState("");
  const [kuld, setKuld] = useState(false);

  useEffect(() => {
    api.GET("/api/egysegek").then((v) => setEgysegek(adat(v)));
    api.GET("/api/public/temak").then((v) => setTemak(adat(v)));
    api.GET("/api/public/campusok").then((v) => setCampusok(adat(v)));
    if (id) api.GET("/api/rendezvenyek/{rendezvenyId}", { params: { path: { rendezvenyId: +id } } }).then((v) => {
      const r = adat(v);
      setU({ ...URES, ...r, leiras: r.leiras ?? "", megjegyzes: r.megjegyzes ?? "", egyseg_id: String(r.egyseg_id),
        tema_idk: r.temak.map((t) => t.id), campus_idk: r.campusok.map((c) => c.id),
        kezdes: falidoMezo(r.kezdes), befejezes: falidoMezo(r.befejezes), felelosok: r.felelosok });
    });
  }, [id]);

  const allit = <K extends keyof Urlap>(k: K, v: Urlap[K]) => setU({ ...u, [k]: v });
  const felelos = (i: number, f: Partial<Felelos>) => allit("felelosok", u.felelosok.map((x, j) => (j === i ? { ...x, ...f } : x)));

  const ment = async (e: FormEvent) => {
    e.preventDefault();
    const helyi = ellenoriz(u);
    setHibak(helyi);
    setCim(Object.keys(helyi).length ? "A rendezvény nem menthető, mert hiányos vagy hibás." : "");
    if (Object.keys(helyi).length) return;
    const torzs = {
      cim: u.cim, helyszin: u.helyszin, lathatosag: u.lathatosag, kiemelt: u.kiemelt,
      egyseg_id: +u.egyseg_id, tema_idk: u.tema_idk, campus_idk: u.campus_idk,
      kezdes: budapestiIso(u.kezdes), befejezes: budapestiIso(u.befejezes),
      felelosok: u.felelosok.filter((f) => f.nev.trim() || f.email.trim()),
      ...(u.leiras ? { leiras: u.leiras } : {}), ...(u.megjegyzes ? { megjegyzes: u.megjegyzes } : {}),
    };
    setKuld(true);
    try {
      const r = id
        ? adat(await api.PATCH("/api/rendezvenyek/{rendezvenyId}", { params: { path: { rendezvenyId: +id } }, body: torzs }))
        : adat(await api.POST("/api/rendezvenyek", { body: torzs }));
      navigal(`/rendezvenyek/${r.id}`, { state: { figyelmeztetesek: r.figyelmeztetesek } });
    } catch (hiba) {
      if (hiba instanceof ApiHiba) {
        setHibak(mezoHibak(hiba.problema));
        setCim(hiba.problema.detail ?? hiba.problema.title);
      } else throw hiba;
    } finally {
      setKuld(false);
    }
  };

  return (
    <section>
      <h1>{id ? "Rendezvény szerkesztése" : "Új rendezvény"}</h1>
      <HibaOsszegzo cim={cim} hibak={hibak} />
      <form onSubmit={ment} noValidate>
        <Mezo cimke="Cím" required value={u.cim} hiba={hibak.cim} maxLength={200} onChange={(e) => allit("cim", e.target.value)} />
        <Mezo cimke="Leírás" tobbsoros value={u.leiras} hiba={hibak.leiras} onChange={(e) => allit("leiras", e.target.value)} />
        <div className="ketoszlop">
          <Mezo cimke="Kezdés" type="datetime-local" required value={u.kezdes} hiba={hibak.kezdes}
            sugo="budapesti idő szerint" onChange={(e) => allit("kezdes", e.target.value)} />
          <Mezo cimke="Befejezés" type="datetime-local" required value={u.befejezes} hiba={hibak.befejezes}
            sugo="budapesti idő szerint" onChange={(e) => allit("befejezes", e.target.value)} />
        </div>
        <Mezo cimke="Helyszín" required value={u.helyszin} hiba={hibak.helyszin} onChange={(e) => allit("helyszin", e.target.value)} />
        <Valasztok cim="Campus" mezo="campus_idk" lista={campusok} kivalasztva={u.campus_idk} hiba={hibak.campus_idk}
          valtozik={(v) => allit("campus_idk", v)} />
        <Valasztok cim="Téma" mezo="tema_idk" lista={temak} kivalasztva={u.tema_idk} hiba={hibak.tema_idk}
          valtozik={(v) => allit("tema_idk", v)} />
        <Mezo cimke="Szervező egység" required value={u.egyseg_id} hiba={hibak.egyseg_id} onChange={(e) => allit("egyseg_id", e.target.value)}>
          <option value="">válassz…</option>
          {egysegek.map((e) => <option key={e.id} value={e.id}>{e.nev}</option>)}
        </Mezo>
        <Mezo cimke="Láthatóság" required value={u.lathatosag} hiba={hibak.lathatosag}
          onChange={(e) => allit("lathatosag", e.target.value as Urlap["lathatosag"])}>
          <option value="nyilvanos">Nyilvános</option>
          <option value="egyetemi">Egyetemi (bejelentkezett munkatársaknak)</option>
          <option value="egysegen_beluli">Egységen belüli (munkatársaknak, az egység belügye)</option>
        </Mezo>
        <div className="mezo">
          <label><input type="checkbox" checked={u.kiemelt} onChange={(e) => allit("kiemelt", e.target.checked)} /> Kiemelt rendezvény</label>
        </div>
        <fieldset aria-describedby={hibak.felelosok ? "felelos-hiba" : undefined}>
          <legend>Felelősök <span aria-hidden="true">*</span></legend>
          {hibak.felelosok && <p id="felelos-hiba" className="hiba">{hibak.felelosok}</p>}
          {u.felelosok.map((f, i) => (
            <div className="ketoszlop" key={i}>
              <Mezo cimke={`${i + 1}. felelős neve`} value={f.nev} onChange={(e) => felelos(i, { nev: e.target.value })} />
              <Mezo cimke={`${i + 1}. felelős e-mail-címe`} type="email" value={f.email} onChange={(e) => felelos(i, { email: e.target.value })} />
            </div>
          ))}
          <button type="button" onClick={() => allit("felelosok", [...u.felelosok, { nev: "", email: "" }])}>További felelős</button>
        </fieldset>
        <Mezo cimke="Belső megjegyzés" sugo="csak a munkatársak látják" tobbsoros value={u.megjegyzes} hiba={hibak.megjegyzes}
          onChange={(e) => allit("megjegyzes", e.target.value)} />
        <button type="submit" className="elsodleges" disabled={kuld}>{kuld ? "Mentés…" : id ? "Mentés" : "Mentés piszkozatként"}</button>
      </form>
    </section>
  );
}

/** Jelölőnégyzet-csoport (téma, campus): tetszőleges kombináció, legalább egy (REQ-204, REQ-205). */
function Valasztok({ cim, mezo, lista, kivalasztva, hiba, valtozik }: {
  cim: string; mezo: string; lista: Cimke[]; kivalasztva: number[]; hiba?: string; valtozik: (v: number[]) => void;
}) {
  const hibaId = `${mezo}-hiba`;
  return (
    <fieldset className="valasztok" id={mezo} aria-describedby={hiba ? hibaId : undefined} aria-invalid={hiba ? true : undefined}>
      <legend>{cim} <span aria-hidden="true">*</span></legend>
      {hiba && <p id={hibaId} className="hiba">{hiba}</p>}
      {lista.map((c) => (
        <label key={c.id}>
          <input type="checkbox" checked={kivalasztva.includes(c.id)}
            onChange={(e) => valtozik(e.target.checked ? [...kivalasztva, c.id] : kivalasztva.filter((x) => x !== c.id))} />
          {" "}{c.nev}
        </label>
      ))}
    </fieldset>
  );
}
