import { StyleSheet } from "react-native";

/** Közös stílus: PE-kék, legalább 16 pontos szöveg, 44 pontos érintési felület (WCAG 2.2: 2.5.8). */
export const s = StyleSheet.create({
  cim: { fontSize: 18, fontWeight: "700", color: "#1b3a57" },
  szoveg: { fontSize: 16, color: "#1f2933" },
  megjegyzes: { fontSize: 15, color: "#285780", fontWeight: "600", marginTop: 4 },
  gomb: { backgroundColor: "#285780", borderRadius: 4, paddingVertical: 12, paddingHorizontal: 16, minHeight: 44, alignItems: "center" },
  gombSzoveg: { color: "#ffffff", fontSize: 16, fontWeight: "600" },
  masodlagos: { borderWidth: 1, borderColor: "#285780", borderRadius: 4, paddingVertical: 12, paddingHorizontal: 16, minHeight: 44, alignItems: "center" },
});
