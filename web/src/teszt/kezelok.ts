/**
 * Hamis API a felületi tesztekhez (MSW). Az adatok a szerződés típusait követik (schema.d.ts),
 * így ha a szerződés változik, a fordító itt is jelez.
 */
import { http, HttpResponse } from "msw";
import { setupServer } from "msw/node";
import type { Felhasznalo, NyilvanosRendezveny, Problema, Rendezveny } from "../api/kliens";

export const INF = { id: 1, nev: "Informatikai Intézet", kar: "Műszaki Informatikai Kar" };
export const GTK = { id: 2, nev: "Gazdaságtudományi Kar Dékáni Hivatal", kar: "Gazdaságtudományi Kar" };

// A 0006-os migráció törzsadatai, név szerint rendezve (ahogy az API adja)
export const TEMAK = [{ id: 1, nev: "Egyetemi élet" }, { id: 2, nev: "Fenntarthatóság" }, { id: 3, nev: "Kultúra" },
  { id: 4, nev: "Tudomány" }, { id: 5, nev: "Sport" }];
export const CAMPUSOK = [{ id: 2, nev: "Ajka" }, { id: 3, nev: "Nagykanizsa" }, { id: 1, nev: "Veszprém" }, { id: 4, nev: "Zalaegerszeg" }];

export const nyilvanos: NyilvanosRendezveny[] = [
  { id: 1, cim: "Nyílt labornap", leiras: null, kezdes: "2027-05-10T10:00:00+02:00", befejezes: "2027-05-10T13:00:00+02:00",
    helyszin: "Egyetem u. 10.", egyseg: INF, temak: [TEMAK[3]], campusok: [CAMPUSOK[2]], elmarad: false },
  { id: 2, cim: "Pénzügyi kerekasztal", leiras: "Beszélgetés", kezdes: "2027-05-12T16:00:00+02:00",
    befejezes: "2027-05-12T18:00:00+02:00", helyszin: "Aula", egyseg: GTK,
    temak: [TEMAK[0], TEMAK[2]], campusok: [CAMPUSOK[3]], elmarad: true },
];

export const szervezo: Felhasznalo = { id: 1, nev: "Szervező Szilvia", email: "szervezo@pelda.hu",
  szerepkorok: [{ id: 1, egyseg_id: 1, szerep: "szervezo" }] };
/** Szerepkör nélküli munkatárs: közös karbantartás mellett ő is mindent megtehet (ADR-0006). */
export const munkatars: Felhasznalo = { id: 2, nev: "Munkatárs Mária", email: "munkatars@pelda.hu", szerepkorok: [] };

export function rendezveny(r: Partial<Rendezveny> = {}): Rendezveny {
  return {
    id: 7, cim: "Nyílt labornap", kezdes: "2027-05-10T10:00:00+02:00", befejezes: "2027-05-10T13:00:00+02:00",
    helyszin: "Egyetem u. 10.", egyseg_id: 1, temak: [TEMAK[3]], campusok: [CAMPUSOK[2]], lathatosag: "nyilvanos", kiemelt: false,
    felelosok: [{ nev: "Szervező Szilvia", email: "szervezo@pelda.hu" }], allapot: "piszkozat",
    letrehozva: "2026-12-01T09:00:00+01:00", igenyek: [], mediaigenyek: [], dokumentumok: [], figyelmeztetesek: [], ...r,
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
  http.get("*/api/public/temak", () =>
    HttpResponse.json([...TEMAK].sort((a, b) => a.nev.localeCompare(b.nev, "hu")))),
  http.get("*/api/public/campusok", () => HttpResponse.json(CAMPUSOK)),
);
