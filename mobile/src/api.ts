/** A nyilvános API kliense (SPEC 005, REQ-403). Csak a nyilvános végpontokat használja: bejelentkezés nincs. */
export const API_CIM = process.env.EXPO_PUBLIC_API_CIM ?? "http://localhost:8000";

export type Cimke = { id: number; nev: string };
export type Rendezveny = {
  id: number;
  cim: string;
  leiras?: string;
  kezdes: string;
  befejezes: string;
  helyszin: string;
  egyseg: { id: number; nev: string; kar?: string };
  temak: Cimke[];
  campusok: Cimke[];
  elmarad: boolean;
};

async function kerd<T>(ut: string, init?: RequestInit): Promise<T> {
  const v = await fetch(API_CIM + ut, { ...init, headers: { Accept: "application/json", ...init?.headers } });
  if (!v.ok) throw new Error(`A szerver hibával válaszolt (${v.status}).`);
  return (v.status === 204 ? undefined : await v.json()) as T;
}

export function rendezvenyek(campus: number[] = [], most: Date = new Date()): Promise<Rendezveny[]> {
  const p = new URLSearchParams({ tol: most.toISOString() });
  campus.forEach((c) => p.append("campus", String(c)));
  return kerd(`/api/public/events?${p}`);
}

export function campusok(): Promise<Cimke[]> {
  return kerd("/api/public/campusok");
}

function push(ut: string, token: string, rendezvenyId: number): Promise<void> {
  return kerd(`/api/public/${ut}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ token, rendezveny_id: rendezvenyId }),
  });
}

export const feliratkozas = (token: string, id: number) => push("push-feliratkozasok", token, id);
export const leiratkozas = (token: string, id: number) => push("push-leiratkozasok", token, id);
