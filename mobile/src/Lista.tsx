import { FlatList, Pressable, StyleSheet, Text, View } from "react-native";
import type { Cimke, Rendezveny } from "./api";
import { idopont } from "./ido";
import { s } from "./stilus";

type Props = {
  rendezvenyek: Rendezveny[];
  campusok: Cimke[];
  szuro: number[];
  szurValt: (id: number) => void;
  valaszt: (r: Rendezveny) => void;
  kovetett: Set<number>;
};

/** REQ-403: a közelgő nyilvános rendezvények, campus szerinti szűréssel. */
export function Lista({ rendezvenyek, campusok, szuro, szurValt, valaszt, kovetett }: Props) {
  return (
    <FlatList
      data={rendezvenyek}
      keyExtractor={(r) => String(r.id)}
      ListHeaderComponent={
        <View style={stilus.szurok} accessibilityRole="toolbar" accessibilityLabel="Szűrés campus szerint">
          {campusok.map((c) => {
            const be = szuro.includes(c.id);
            return (
              <Pressable
                key={c.id}
                onPress={() => szurValt(c.id)}
                accessibilityRole="button"
                accessibilityState={{ selected: be }}
                style={[stilus.szuro, be && stilus.szuroBe]}
              >
                <Text style={be ? stilus.szuroSzovegBe : s.szoveg}>{be ? `${c.nev} (kiválasztva)` : c.nev}</Text>
              </Pressable>
            );
          })}
        </View>
      }
      ListEmptyComponent={<Text style={s.szoveg}>Nincs közelgő nyilvános rendezvény.</Text>}
      renderItem={({ item: r }) => (
        <Pressable onPress={() => valaszt(r)} accessibilityRole="button" style={stilus.sor}>
          <Text style={s.cim}>{r.elmarad ? `Elmarad: ${r.cim}` : r.cim}</Text>
          <Text style={s.szoveg}>{idopont(r.kezdes)}</Text>
          <Text style={s.szoveg}>
            {r.helyszin} · {r.campusok.map((c) => c.nev).join(", ")}
          </Text>
          {kovetett.has(r.id) && <Text style={s.megjegyzes}>Követed</Text>}
        </Pressable>
      )}
    />
  );
}

const stilus = StyleSheet.create({
  szurok: { flexDirection: "row", flexWrap: "wrap", gap: 8, paddingBottom: 12 },
  szuro: { borderWidth: 1, borderColor: "#285780", borderRadius: 4, paddingHorizontal: 10, paddingVertical: 8, minHeight: 44, justifyContent: "center" },
  szuroBe: { backgroundColor: "#285780" },
  szuroSzovegBe: { color: "#ffffff", fontSize: 16 },
  sor: { paddingVertical: 12, borderBottomWidth: 1, borderBottomColor: "#d8dee6", minHeight: 44 },
});
