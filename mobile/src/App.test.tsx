import { fireEvent, render, screen, waitFor } from "@testing-library/react-native";
import AsyncStorage from "@react-native-async-storage/async-storage";
import App from "../App";
import * as api from "./api";
import * as ertesites from "./ertesites";

jest.mock("@react-native-async-storage/async-storage", () =>
  require("@react-native-async-storage/async-storage/jest/async-storage-mock"),
);
jest.mock("react-native-safe-area-context", () => require("react-native-safe-area-context/jest/mock").default);
jest.mock("./ertesites", () => ({ pushToken: jest.fn() }));
jest.mock("./api", () => ({
  ...jest.requireActual("./api"),
  rendezvenyek: jest.fn(),
  campusok: jest.fn(),
  feliratkozas: jest.fn(),
  leiratkozas: jest.fn(),
}));
const m = api as jest.Mocked<typeof api>;

const R: api.Rendezveny = {
  id: 7,
  cim: "Nyílt nap",
  kezdes: "2027-05-10T08:00:00Z",
  befejezes: "2027-05-10T12:00:00Z",
  helyszin: "Egyetem u. 10.",
  egyseg: { id: 1, nev: "Informatikai Intézet" },
  temak: [{ id: 4, nev: "Tudomány" }],
  campusok: [{ id: 1, nev: "Veszprém" }],
  elmarad: false,
};

describe("App (REQ-403, REQ-404)", () => {
  beforeEach(async () => {
    jest.clearAllMocks();
    await AsyncStorage.clear();
    m.rendezvenyek.mockResolvedValue([R]);
    m.campusok.mockResolvedValue([{ id: 1, nev: "Veszprém" }]);
    m.feliratkozas.mockResolvedValue();
  });

  it("listáz, a részletek között követhető, és a token a szerverre kerül", async () => {
    (ertesites.pushToken as jest.Mock).mockResolvedValue("ExponentPushToken[abcdefghij12]");
    const fel = m.feliratkozas;
    await render(<App />);
    await fireEvent.press(await screen.findByText("Nyílt nap"));
    await fireEvent.press(screen.getByRole("button", { name: "Követem" }));
    await waitFor(() => expect(fel).toHaveBeenCalledWith("ExponentPushToken[abcdefghij12]", 7));
    expect(await screen.findByText(/értesítést kapsz, ha a rendezvény elmarad/)).toBeTruthy();
    expect(screen.getByRole("button", { name: "Követés megszüntetése" })).toBeTruthy();
  });

  it("engedély nélkül is követhető, de szövegesen jelzi, hogy értesítés nem jön", async () => {
    (ertesites.pushToken as jest.Mock).mockResolvedValue(null);
    const fel = m.feliratkozas;
    await render(<App />);
    await fireEvent.press(await screen.findByText("Nyílt nap"));
    await fireEvent.press(screen.getByRole("button", { name: "Követem" }));
    expect(await screen.findByText(/értesítést nem kapsz/)).toBeTruthy();
    expect(fel).not.toHaveBeenCalled();
  });

  it("a campusszűrő újratölti a listát a kiválasztott campusszal", async () => {
    await render(<App />);
    await fireEvent.press(await screen.findByRole("button", { name: "Veszprém" }));
    await waitFor(() => expect(m.rendezvenyek).toHaveBeenLastCalledWith([1]));
    expect(screen.getByRole("button", { name: "Veszprém (kiválasztva)" })).toBeTruthy();
  });

  it("hálózati hibánál szöveges hibaüzenet", async () => {
    m.rendezvenyek.mockRejectedValue(new Error("offline"));
    await render(<App />);
    expect(await screen.findByText(/nem tölthetők be/)).toBeTruthy();
  });
});
