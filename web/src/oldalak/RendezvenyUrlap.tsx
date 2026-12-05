/** Rendezvény létrehozása és szerkesztése (REQ-001…004). A szerver hibái mezőnként jelennek meg (REQ-002). */
import { useEffect, useState, type FormEvent } from "react";
import { useNavigate, useParams } from "react-router";
import { adat, api, ApiHiba, mezoHibak, type Rendezveny, type Sema } from "../api/kliens";
import { HibaOsszegzo } from "../komponensek/HibaOsszegzo";
import { Mezo } from "../komponensek/Mezo";
import { useAzonositas } from "../azonositas";
import { budapestiIso, falidoMezo } from "../ido";

type Felelos = Sema<"Felelos">;
interface Urlap {
  cim: string; leiras: string; kezdes: string; befejezes: string; helyszin: string; egyseg_id: string; tipus_id: string;
  lathatosag: Rendezveny["lathatosag"]; kiemelt: boolean; megjegyzes: string; felelosok: Felelos[];
}
const URES: Urlap = {
  cim: "", leiras: "", kezdes: "", befejezes: "", helyszin: "", egyseg_id: "", tipus_id: "", lathatosag: "nyilvanos",
  kiemelt: false, megjegyzes: "", felelosok: [{ nev: "", email: "" }],
};

/** Ugyanaz a szabály, mint a szerveren (REQ-002, REQ-003) – a szerver akkor is ellenőriz, ha ez átcsúszik. */
export function ellenoriz(u: Urlap): Record<string, string> {
  const h: Record<string, string> = {};
  for (const m of ["cim", "kezdes", "befejezes", "helyszin", "egyseg_id", "tipus_id"] as const) if (!u[m].trim()) h[m] = "kötelező mező";
  if (!u.felelosok.some((f) => f.nev.trim() && f.email.trim())) h.felelosok = "legalább egy felelős kell névvel és e-mail-címmel";
  if (u.kezdes && u.befejezes && u.befejezes <= u.kezdes) h.befejezes = "a befejezésnek később kell lennie a kezdésnél";
  return h;
}

export function RendezvenyUrlap() {
  const { id } = useParams();
  const navigal = useNavigate();
  const { felhasznalo } = useAzonositas();
  const [u, setU] = useState<Urlap>(URES);
  const [egysegek, setEgysegek] = useState<Sema<"Egyseg">[]>([]);
  const [tipusok, setTipusok] = useState<Sema<"RendezvenyTipus">[]>([]);
  const [hibak, setHibak] = useState<Record<string, string>>({});
  const [cim, setCim] = useState("");
  const [kuld, setKuld] = useState(false);

  useEffect(() => {
    api.GET("/api/egysegek").then((v) => setEgysegek(adat(v)));
    api.GET("/api/public/tipusok").then((v) => setTipusok(adat(v)));
    if (id) api.GET("/api/rendezvenyek/{rendezvenyId}", { params: { path: { rendezvenyId: +id } } }).then((v) => {
      const r = adat(v);
      setU({ ...URES, ...r, leiras: r.leiras ?? "", megjegyzes: r.megjegyzes ?? "", egyseg_id: String(r.egyseg_id),
        tipus_id: r.tipus_id ? String(r.tipus_id) : "",
        kezdes: falidoMezo(r.kezdes), befejezes: falidoMezo(r.befejezes), felelosok: r.felelosok });
    });
  }, [id]);

  const sajat = egysegek.filter((e) => felhasznalo?.szerepkorok.some((sz) => sz.szerep === "szervezo" && sz.egyseg_id === e.id));
  const allit = <K extends keyof Urlap>(k: K, v: Urlap[K]) => setU({ ...u, [k]: v });
  const felelos = (i: number, f: Partial<Felelos>) => allit("felelosok", u.felelosok.map((x, j) => (j === i ? { ...x, ...f } : x)));

  const ment = async (e: FormEvent) => {
    e.preventDefault();
    const helyi = ellenoriz(u);
    setHibak(helyi);
    setCim(Object.keys(helyi).length ? "A rendezvény nem menthető, mert hiányos vagy hibás." : "");
    if (Object.keys(helyi).length) return;
    const torzs = {
      cim: u.cim, helyszin: u.helyszin, lathatosag: u.lathatosag, kiemelt: u.kiemelt, tipus_id: +u.tipus_id,
      kezdes: budapestiIso(u.kezdes), befejezes: budapestiIso(u.befejezes),
      felelosok: u.felelosok.filter((f) => f.nev.trim() || f.email.trim()),
      ...(u.leiras ? { leiras: u.leiras } : {}), ...(u.megjegyzes ? { megjegyzes: u.megjegyzes } : {}),
    };
    setKuld(true);
    try {
      const r = id
        ? adat(await api.PATCH("/api/rendezvenyek/{rendezvenyId}", { params: { path: { rendezvenyId: +id } }, body: torzs }))
        : adat(await api.POST("/api/rendezvenyek", { body: { ...torzs, egyseg_id: +u.egyseg_id } }));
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
        {!id && (
          <Mezo cimke="Szervező egység" required value={u.egyseg_id} hiba={hibak.egyseg_id} onChange={(e) => allit("egyseg_id", e.target.value)}>
            <option value="">válassz…</option>
            {sajat.map((e) => <option key={e.id} value={e.id}>{e.nev}</option>)}
          </Mezo>
        )}
        <Mezo cimke="Rendezvénytípus" required value={u.tipus_id} hiba={hibak.tipus_id} onChange={(e) => allit("tipus_id", e.target.value)}>
          <option value="">válassz…</option>
          {tipusok.map((t) => <option key={t.id} value={t.id}>{t.nev}</option>)}
        </Mezo>
        <Mezo cimke="Láthatóság" required value={u.lathatosag} hiba={hibak.lathatosag}
          onChange={(e) => allit("lathatosag", e.target.value as Urlap["lathatosag"])}>
          <option value="nyilvanos">Nyilvános</option>
          <option value="egyetemi">Egyetemi (bejelentkezett munkatársaknak)</option>
          <option value="egysegen_beluli">Egységen belüli</option>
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
        <Mezo cimke="Megjegyzés a jóváhagyónak" tobbsoros value={u.megjegyzes} hiba={hibak.megjegyzes}
          onChange={(e) => allit("megjegyzes", e.target.value)} />
        <button type="submit" className="elsodleges" disabled={kuld}>{kuld ? "Mentés…" : "Mentés piszkozatként"}</button>
      </form>
    </section>
  );
}
