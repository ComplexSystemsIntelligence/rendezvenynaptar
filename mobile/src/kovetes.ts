/** A követett rendezvények az eszközön (REQ-404): nincs fiók, nincs személyes adat. */
import AsyncStorage from "@react-native-async-storage/async-storage";

const KULCS = "rn.kovetett";

export async function kovetettek(): Promise<Set<number>> {
  const ertek = await AsyncStorage.getItem(KULCS);
  return new Set(ertek ? (JSON.parse(ertek) as number[]) : []);
}

export async function beallit(id: number, kovet: boolean): Promise<Set<number>> {
  const halmaz = await kovetettek();
  if (kovet) halmaz.add(id);
  else halmaz.delete(id);
  await AsyncStorage.setItem(KULCS, JSON.stringify([...halmaz]));
  return halmaz;
}
