/**
 * Hamis API a felületi tesztekhez (MSW). Az adatok a szerződés típusait követik (schema.d.ts),
 * így ha a szerződés változik, a fordító itt is jelez.
 */
import { http, HttpResponse } from "msw";
import { setupServer } from "msw/node";
import type { Felhasznalo, NyilvanosRendezveny, Problema, Rendezveny } from "../api/kliens";

export const INF = { id: 1, nev: "Informatikai Intézet", kar: "Műszaki Informatikai Kar" };
export const GTK = { id: 2, nev: "Gazdaságtudományi Kar Dékáni Hivatal", kar: "Gazdaságtudományi Kar" };

export const nyilvanos: NyilvanosRendezveny[] = [
  { id: 1, cim: "Nyílt labornap", leiras: null, kezdes: "2027-05-10T10:00:00+02:00", befejezes: "2027-05-10T13:00:00+02:00",
    helyszin: "Egyetem u. 10.", egyseg: INF, tipus: { id: 2, nev: "Nyílt nap" }, elmarad: false },
  { id: 2, cim: "Pénzügyi kerekasztal", leiras: "Beszélgetés", kezdes: "2027-05-12T16:00:00+02:00",
    befejezes: "2027-05-12T18:00:00+02:00", helyszin: "Aula", egyseg: GTK, tipus: { id: 1, nev: "Előadás" }, elmarad: true },
];

export const szervezo: Felhasznalo = { id: 1, nev: "Szervező Szilvia", email: "szervezo@pelda.hu",
  szerepkorok: [{ id: 1, egyseg_id: 1, szerep: "szervezo" }] };
export const jovahagyo: Felhasznalo = { id: 2, nev: "Jóváhagyó János", email: "jovahagyo@pelda.hu",
  szerepkorok: [{ id: 2, egyseg_id: 1, szerep: "jovahagyo" }] };
export const masJovahagyo: Felhasznalo = { id: 3, nev: "GTK Gábor", email: "gtk@pelda.hu",
  szerepkorok: [{ id: 3, egyseg_id: 2, szerep: "jovahagyo" }] };

export function rendezveny(r: Partial<Rendezveny> = {}): Rendezveny {
  return {
    id: 7, cim: "Nyílt labornap", kezdes: "2027-05-10T10:00:00+02:00", befejezes: "2027-05-10T13:00:00+02:00",
    helyszin: "Egyetem u. 10.", egyseg_id: 1, tipus_id: 2, lathatosag: "nyilvanos", kiemelt: false,
    felelosok: [{ nev: "Szervező Szilvia", email: "szervezo@pelda.hu" }], allapot: "piszkozat",
    letrehozva: "2026-12-01T09:00:00+01:00", igenyek: [], mediaigenyek: [], figyelmeztetesek: [], ...r,
  };
}

export const problema = (status: number, detail: string, hibak?: Problema["hibak"]) =>
  HttpResponse.json({ type: "about:blank", title: "Hiba", status, detail, hibak } satisfies Problema, {
    status, headers: { "Content-Type": "application/problem+json" },
  });

export const bejelentkezve = (f: Felhasznalo | null) =>
  http.get("*/api/me", () => (f ? HttpResponse.json(f) : problema(401, "Ehhez be kell jelentkezni.")));

export const szerver = setupServer(
  bejelentkezve(null),
  http.get("*/api/public/events", () => HttpResponse.json(nyilvanos)),
  http.get("*/api/egysegek", () => HttpResponse.json([INF, GTK])),
  http.get("*/api/public/tipusok", () => HttpResponse.json([{ id: 1, nev: "Előadás" }, { id: 2, nev: "Nyílt nap" }])),
);
