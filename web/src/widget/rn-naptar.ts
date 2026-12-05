/**
 * Beágyazható naptár a kari honlapokra (SPEC 002, REQ-110, REQ-111).
 *
 *   <script type="module" src="https://rendezvenynaptar.uni-pannon.hu/widget/rn-naptar.js"></script>
 *   <rn-naptar api="https://rendezvenynaptar.uni-pannon.hu" egyseg="2" tema="3,5" campus="1" darab="5"></rn-naptar>
 *
 * Bármely honlap beágyazhatja (K-08); szűrés szervezeti egységre, témára és campusra (REQ-110, REQ-206).
 * A `tema` és a `campus` vesszővel elválasztott azonosítólista; több érték esetén bármelyik egyezése elég.
 * Az azonosítók: /api/public/temak és /api/public/campusok.
 *
 * Saját árnyék-DOM-ban rajzol, így a befogadó oldal stílusa nem rontja el, és ő sem rontja el a befogadót.
 * Csak a nyilvános API-t olvassa; a böngésző a CORS-beállítás alapján engedi (REQ-111).
 */
import { megjelenit, oraPerc } from "../ido";

interface Esemeny {
  id: number; cim: string; kezdes: string; befejezes: string; helyszin: string;
  egyseg: { id: number; nev: string }; temak: { id: number; nev: string }[]; campusok: { id: number; nev: string }[];
  elmarad: boolean;
}

const STILUS = `
  :host { display: block; font-family: "IBM Plex Sans", system-ui, sans-serif; color: #1f2933; }
  section { border-top: 4px solid #285780; padding: .5rem 0; }
  h2 { font-size: 1.1rem; color: #1b3a57; margin: .25rem 0 .5rem; }
  ul { list-style: none; margin: 0; padding: 0; }
  li { padding: .4rem 0; border-bottom: 1px solid #c9d3de; }
  .cim { font-weight: 600; }
  .elmarad { color: #a12f2f; font-weight: 700; }
  .reszlet { font-size: .9rem; color: #5b6470; }
  a { color: #285780; }
`;

export class RnNaptar extends HTMLElement {
  static observedAttributes = ["api", "egyseg", "tema", "campus", "darab", "cim"];
  private gyoker = this.attachShadow({ mode: "open" });

  connectedCallback() { void this.frissit(); }
  attributeChangedCallback() { if (this.isConnected) void this.frissit(); }

  async frissit(): Promise<void> {
    const api = (this.getAttribute("api") ?? "").replace(/\/$/, "");
    const darab = Math.min(Math.max(Number(this.getAttribute("darab") ?? 5) || 5, 1), 50);
    const egyseg = this.getAttribute("egyseg");
    const cim = this.getAttribute("cim") ?? "Közelgő rendezvények";
    this.rajzol(cim, `<p aria-live="polite">Betöltés…</p>`, api);
    try {
      const url = new URL(`${api}/api/public/events`, location.href);
      if (egyseg) url.searchParams.set("egyseg", egyseg);
      for (const nev of ["tema", "campus"]) {
        for (const id of (this.getAttribute(nev) ?? "").split(",").map((s) => s.trim()).filter((s) => /^\d+$/.test(s))) {
          url.searchParams.append(nev, id);
        }
      }
      const valasz = await fetch(url, { credentials: "omit" });
      if (!valasz.ok) throw new Error(String(valasz.status));
      const esemenyek = ((await valasz.json()) as Esemeny[]).slice(0, darab);
      this.rajzol(cim, esemenyek.length ? this.lista(esemenyek) : "<p>Nincs közelgő nyilvános rendezvény.</p>", api);
    } catch {
      this.rajzol(cim, `<p role="alert">A naptár most nem érhető el.</p>`, api);
    }
  }

  private lista(esemenyek: Esemeny[]): string {
    const e = (s: string) => s.replace(/[&<>"']/g, (k) => `&#${k.charCodeAt(0)};`);  // a tartalom szövegként jelenik meg
    return `<ul>${esemenyek.map((x) => `
      <li>
        <span class="cim">${x.elmarad ? `<del>${e(x.cim)}</del> <span class="elmarad">Elmarad</span>` : e(x.cim)}</span><br>
        <span class="reszlet"><time datetime="${e(x.kezdes)}">${e(megjelenit(x.kezdes))}</time>–${e(oraPerc(x.befejezes))} · ${e(x.helyszin)}${x.campusok?.length ? ` (${e(x.campusok.map((c) => c.nev).join(", "))})` : ""}</span>
      </li>`).join("")}</ul>`;
  }

  private rajzol(cim: string, tartalom: string, api: string) {
    this.gyoker.innerHTML = `<style>${STILUS}</style>
      <section aria-label="${cim.replace(/"/g, "&quot;")}">
        <h2>${cim.replace(/</g, "&lt;")}</h2>${tartalom}
        <p><a href="${api || "/"}/" target="_top">A teljes egyetemi naptár</a></p>
      </section>`;
  }
}

if (!customElements.get("rn-naptar")) customElements.define("rn-naptar", RnNaptar);
