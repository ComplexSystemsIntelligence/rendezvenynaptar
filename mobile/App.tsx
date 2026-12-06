import { StatusBar } from "expo-status-bar";
import { useCallback, useEffect, useState } from "react";
import { Text, View } from "react-native";
import { SafeAreaProvider, SafeAreaView } from "react-native-safe-area-context";
import * as api from "./src/api";
import { pushToken } from "./src/ertesites";
import { beallit, kovetettek } from "./src/kovetes";
import { Lista } from "./src/Lista";
import { Reszlet } from "./src/Reszlet";
import { s } from "./src/stilus";

/** A rendezvénynaptár mobilalkalmazása (SPEC 005): nyilvános rendezvények, követés, push-értesítés. */
export default function App() {
  const [lista, setLista] = useState<api.Rendezveny[]>([]);
  const [campusok, setCampusok] = useState<api.Cimke[]>([]);
  const [szuro, setSzuro] = useState<number[]>([]);
  const [kivalasztott, setKivalasztott] = useState<api.Rendezveny | null>(null);
  const [kovetett, setKovetett] = useState<Set<number>>(new Set());
  const [hiba, setHiba] = useState<string | null>(null);
  const [uzenet, setUzenet] = useState<string | null>(null);

  const betolt = useCallback(async () => {
    try {
      setHiba(null);
      setLista(await api.rendezvenyek(szuro));
    } catch {
      setHiba("A rendezvények nem tölthetők be. Ellenőrizd a hálózati kapcsolatot.");
    }
  }, [szuro]);

  useEffect(() => {
    void betolt();
  }, [betolt]);
  useEffect(() => {
    api.campusok().then(setCampusok).catch(() => setCampusok([]));
    kovetettek().then(setKovetett);
  }, []);

  async function kovetesValt(r: api.Rendezveny) {
    const kovet = !kovetett.has(r.id);
    setKovetett(await beallit(r.id, kovet));
    const token = await pushToken();
    if (!token) {
      setUzenet(kovet ? "Követed, de értesítést nem kapsz: az értesítések nincsenek engedélyezve." : null);
      return;
    }
    try {
      await (kovet ? api.feliratkozas(token, r.id) : api.leiratkozas(token, r.id));
      setUzenet(kovet ? "Követed: értesítést kapsz, ha a rendezvény elmarad, vagy változik az időpontja vagy a helyszíne." : "Már nem követed.");
    } catch {
      setUzenet("A követést nem sikerült rögzíteni a szerveren; próbáld újra később.");
    }
  }

  return (
    <SafeAreaProvider>
    <SafeAreaView style={{ flex: 1, backgroundColor: "#ffffff" }}>
      <StatusBar style="dark" />
      <View style={{ flex: 1, padding: 16, gap: 12 }}>
        <Text style={[s.cim, { fontSize: 22 }]} accessibilityRole="header">
          Pannon Egyetem · Rendezvények
        </Text>
        {hiba ? <Text style={s.megjegyzes}>{hiba}</Text> : null}
        {kivalasztott ? (
          <Reszlet
            r={kivalasztott}
            kovetett={kovetett.has(kivalasztott.id)}
            kovetesValt={() => void kovetesValt(kivalasztott)}
            vissza={() => {
              setKivalasztott(null);
              setUzenet(null);
            }}
            uzenet={uzenet}
          />
        ) : (
          <Lista
            rendezvenyek={lista}
            campusok={campusok}
            szuro={szuro}
            szurValt={(id) => setSzuro((sz) => (sz.includes(id) ? sz.filter((x) => x !== id) : [...sz, id]))}
            valaszt={setKivalasztott}
            kovetett={kovetett}
          />
        )}
      </View>
    </SafeAreaView>
    </SafeAreaProvider>
  );
}
