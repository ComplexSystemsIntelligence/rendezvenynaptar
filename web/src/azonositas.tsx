import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import { api, type Felhasznalo } from "./api/kliens";

type Szerep = Felhasznalo["szerepkorok"][number]["szerep"];

interface Azonositas {
  felhasznalo: Felhasznalo | null;
  betolt: boolean;
  frissit: () => Promise<void>;
  /** Van-e a felhasználónak ilyen szerepe (adott egységben, vagy bármelyikben)? Csak a felület igazítására –
   * a jogosultságot mindig a backend ellenőrzi (NFR-04). */
  van: (szerep: Szerep, egysegId?: number) => boolean;
}

const Kontextus = createContext<Azonositas | null>(null);

export function AzonositasSzolgaltato({ children }: { children: ReactNode }) {
  const [felhasznalo, setF] = useState<Felhasznalo | null>(null);
  const [betolt, setBetolt] = useState(true);
  const frissit = useCallback(async () => {
    const { data } = await api.GET("/api/me");
    setF(data ?? null);
    setBetolt(false);
  }, []);
  useEffect(() => {
    void frissit();
  }, [frissit]);
  const van = (szerep: Szerep, egysegId?: number) =>
    !!felhasznalo?.szerepkorok.some((sz) => sz.szerep === szerep && (egysegId === undefined || sz.egyseg_id === egysegId));
  return <Kontextus.Provider value={{ felhasznalo, betolt, frissit, van }}>{children}</Kontextus.Provider>;
}

export function useAzonositas(): Azonositas {
  const k = useContext(Kontextus);
  if (!k) throw new Error("AzonositasSzolgaltato hiányzik");
  return k;
}
