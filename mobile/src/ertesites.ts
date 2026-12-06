/**
 * Push-token (REQ-404): csak valódi eszközön, a felhasználó engedélyével. Engedély nélkül a követés
 * az eszközön megmarad, de értesítés nem jön – ezt a felület szövegesen jelzi.
 */
import Constants from "expo-constants";
import * as Device from "expo-device";
import * as Notifications from "expo-notifications";
import { Platform } from "react-native";

export async function pushToken(): Promise<string | null> {
  if (!Device.isDevice) return null;
  if (Platform.OS === "android") {
    await Notifications.setNotificationChannelAsync("rendezvenyek", {
      name: "Követett rendezvények",
      importance: Notifications.AndroidImportance.DEFAULT,
    });
  }
  let { status } = await Notifications.getPermissionsAsync();
  if (status !== "granted") status = (await Notifications.requestPermissionsAsync()).status;
  if (status !== "granted") return null;
  const projectId = Constants.expoConfig?.extra?.eas?.projectId;
  try {
    return (await Notifications.getExpoPushTokenAsync(projectId ? { projectId } : undefined)).data;
  } catch {
    return null; // például Expo Go-ban (SDK 53 óta nincs benne push) – fejlesztői build kell
  }
}
