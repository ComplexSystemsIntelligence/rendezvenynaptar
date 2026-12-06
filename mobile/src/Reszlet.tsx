import { Pressable, ScrollView, Text } from "react-native";
import type { Rendezveny } from "./api";
import { idopont } from "./ido";
import { s } from "./stilus";

type Props = {
  r: Rendezveny;
  kovetett: boolean;
  kovetesValt: () => void;
  vissza: () => void;
  uzenet: string | null;
};

/** REQ-403, REQ-404: a rendezvény adatai és a követés (push-értesítés lemondáskor és változáskor). */
export function Reszlet({ r, kovetett, kovetesValt, vissza, uzenet }: Props) {
  return (
    <ScrollView contentContainerStyle={{ gap: 10 }}>
      <Pressable onPress={vissza} accessibilityRole="button" style={s.masodlagos}>
        <Text style={s.szoveg}>Vissza a listához</Text>
      </Pressable>
      <Text style={s.cim} accessibilityRole="header">
        {r.elmarad ? `Elmarad: ${r.cim}` : r.cim}
      </Text>
      <Text style={s.szoveg}>Kezdés: {idopont(r.kezdes)}</Text>
      <Text style={s.szoveg}>Befejezés: {idopont(r.befejezes)}</Text>
      <Text style={s.szoveg}>Helyszín: {r.helyszin}</Text>
      <Text style={s.szoveg}>Szervező: {r.egyseg.nev}</Text>
      <Text style={s.szoveg}>Téma: {r.temak.map((t) => t.nev).join(", ")}</Text>
      {r.leiras ? <Text style={s.szoveg}>{r.leiras}</Text> : null}
      {!r.elmarad && (
        <Pressable onPress={kovetesValt} accessibilityRole="button" style={kovetett ? s.masodlagos : s.gomb}>
          <Text style={kovetett ? s.szoveg : s.gombSzoveg}>{kovetett ? "Követés megszüntetése" : "Követem"}</Text>
        </Pressable>
      )}
      {uzenet ? (
        <Text style={s.megjegyzes} accessibilityLiveRegion="polite">
          {uzenet}
        </Text>
      ) : null}
    </ScrollView>
  );
}
