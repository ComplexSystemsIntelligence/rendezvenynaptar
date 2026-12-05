/**
 * Típusos API-kliens a szerződésből (docs/api/openapi.yaml → schema.d.ts, `pnpm api-tipusok`).
 * Ha a szerződés változik, a fordító mutatja meg, hol kell a felületet igazítani.
 */
import createClient from "openapi-fetch";
import type { components, paths } from "./schema";

export type Sema<N extends keyof components["schemas"]> = components["schemas"][N];
export type Rendezveny = Sema<"Rendezveny">;
export type NyilvanosRendezveny = Sema<"NyilvanosRendezveny">;
export type Felhasznalo = Sema<"Felhasznalo">;
export type Problema = Sema<"Problema">;
export type Mediaigeny = Sema<"Mediaigeny">;
export type Cimke = Sema<"Cimke">;
export type Dokumentum = Sema<"Dokumentum">;

// Ugyanarról a címről szolgáljuk ki (fejlesztésben a Vite proxyja), így a munkamenet-süti működik.
export const api = createClient<paths>({
  baseUrl: globalThis.location?.origin ?? "",
  credentials: "include",
  // Hívásonként oldjuk fel a fetch-et, így a tesztek hamis hálózata (MSW) is elkapja a kéréseket.
  fetch: (keres) => globalThis.fetch(keres),
});

/** Az RFC 9457 hibaválasz mezőnkénti hibái szótárként: { felelosok: "legalább egy elem kell" } */
export function mezoHibak(p: Problema | undefined): Record<string, string> {
  const ki: Record<string, string> = {};
  for (const h of p?.hibak ?? []) ki[h.mezo.split(".")[0]] ??= h.uzenet;
  return ki;
}

export class ApiHiba extends Error {
  readonly problema: Problema;
  constructor(problema: Problema) {
    super(problema.detail ?? problema.title);
    this.problema = problema;
  }
}

/** openapi-fetch válaszból adat vagy ApiHiba – a komponensek így egyszerű try/catch-csel dolgoznak. */
export function adat<T>(v: { data?: T; error?: unknown; response: Response }): T {
  if (v.error !== undefined || !v.response.ok) {
    const p = (v.error as Problema | undefined) ?? { type: "about:blank", title: "Hiba", status: v.response.status };
    throw new ApiHiba(p);
  }
  return v.data as T;
}
