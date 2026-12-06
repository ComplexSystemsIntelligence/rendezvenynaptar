/**
 * A service worker döntései (SPEC 005, REQ-401, REQ-402) – tiszta függvények, hogy tesztelhetők legyenek.
 *
 * - Az alkalmazás oldalai: hálózat előbb, hálózat nélkül a gyorsítótárban lévő index.html (egyoldalas alkalmazás).
 * - A Vite-építés tartalomhashelt fájljai (/assets/): gyorsítótár előbb – a nevük változik, ha a tartalom változik.
 * - A nyilvános adatok (/api/public/ GET): hálózat előbb, hálózat nélkül a legutóbb letöltött válasz.
 * - Minden más (/api/ bejelentkezett kérései, módosítás): csak hálózat – személyes vagy belső adat soha nem kerül
 *   a böngésző gyorsítótárába (NFR-03).
 */
export type Mod = "oldal" | "gyorsitotar-elobb" | "halozat-elobb";

const NYILVANOS_API = /^\/api\/public\/(events|temak|campusok)$/;

export function strategia(url: URL, modszer: string, mod: string, sajatEredet: string): Mod | null {
  if (modszer !== "GET" || url.origin !== sajatEredet) return null;
  if (mod === "navigate" && !url.pathname.startsWith("/api/")) return "oldal";
  if (url.pathname.startsWith("/assets/")) return "gyorsitotar-elobb";
  if (NYILVANOS_API.test(url.pathname)) return "halozat-elobb";
  return null;
}

export interface Tar {
  match(kulcs: Request | string): Promise<Response | undefined>;
  put(kulcs: Request | string, valasz: Response): Promise<void>;
}

export async function valasz(
  mod: Mod,
  keres: Request,
  tar: Tar,
  halozat: (r: Request) => Promise<Response>,
): Promise<Response> {
  if (mod === "gyorsitotar-elobb") {
    const meglevo = await tar.match(keres);
    if (meglevo) return meglevo;
    const friss = await halozat(keres);
    if (friss.ok) await tar.put(keres, friss.clone());
    return friss;
  }
  try {
    const friss = await halozat(keres);
    if (friss.ok) await tar.put(mod === "oldal" ? "/index.html" : keres, friss.clone());
    return friss;
  } catch (hiba) {
    const meglevo = await tar.match(mod === "oldal" ? "/index.html" : keres);
    if (meglevo) return meglevo;
    throw hiba;
  }
}
