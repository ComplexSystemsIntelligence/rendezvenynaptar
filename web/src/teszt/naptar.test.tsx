/** Nyilvános naptár: REQ-040…043, REQ-027 (elmarad), REQ-206 (téma, campus), NFR-03. */
import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { megjelenit } from "./megjelenit";

describe("nyilvános naptár", () => {
  it("REQ-041: a nyilvános API rendezvényei listában, egységgel és helyszínnel", async () => {
    megjelenit("/");
    expect(await screen.findByRole("heading", { name: "Nyílt labornap" })).toBeInTheDocument();
    expect(screen.getByText(/Egyetem u\. 10\. \(Veszprém\) · Informatikai Intézet/)).toBeInTheDocument();
  });

  it("AC-027a: a lemondott rendezvény „Elmarad” jelöléssel, áthúzva", async () => {
    megjelenit("/");
    const cim = await screen.findByRole("heading", { name: /Pénzügyi kerekasztal/ });
    expect(within(cim).getByText("Elmarad")).toBeInTheDocument();
    expect(cim.querySelector("del")).toHaveTextContent("Pénzügyi kerekasztal");
  });

  it("AC-043a: szűrés szervezeti egységre", async () => {
    megjelenit("/");
    await screen.findByRole("heading", { name: "Nyílt labornap" });
    await userEvent.selectOptions(screen.getByLabelText("Szervezeti egység"), "Gazdaságtudományi Kar Dékáni Hivatal");
    expect(screen.queryByRole("heading", { name: "Nyílt labornap" })).not.toBeInTheDocument();
    expect(screen.getByRole("heading", { name: /Pénzügyi kerekasztal/ })).toBeInTheDocument();
  });

  it("AC-206a: szűrés témára; a több témájú rendezvény bármelyikre megjelenik", async () => {
    megjelenit("/");
    await screen.findByRole("heading", { name: "Nyílt labornap" });
    await screen.findByRole("option", { name: "Kultúra" });
    await userEvent.selectOptions(screen.getByLabelText("Téma"), "Kultúra");
    expect(screen.queryByRole("heading", { name: "Nyílt labornap" })).not.toBeInTheDocument();
    expect(screen.getByRole("heading", { name: /Pénzügyi kerekasztal/ })).toBeInTheDocument();
  });

  it("REQ-206: szűrés campusra", async () => {
    megjelenit("/");
    await screen.findByRole("heading", { name: "Nyílt labornap" });
    await screen.findByRole("option", { name: "Zalaegerszeg" });
    await userEvent.selectOptions(screen.getByLabelText("Campus"), "Veszprém");
    expect(screen.getByRole("heading", { name: "Nyílt labornap" })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: /Pénzügyi kerekasztal/ })).not.toBeInTheDocument();
  });

  it("REQ-043: havi nézet táblázatként, a napok celláiban a rendezvényekkel", async () => {
    megjelenit("/?nezet=havi");
    // a teszt a 2027. májusi adatokra lapoz
    const kovetkezo = await screen.findByRole("button", { name: /Következő hónap/ });
    const most = new Date();
    const honapok = (2027 - most.getFullYear()) * 12 + (4 - most.getMonth());
    for (let i = 0; i < honapok; i++) await userEvent.click(kovetkezo);
    const tabla = await screen.findByRole("table", { name: "2027. május rendezvényei" });
    expect(await within(tabla).findByText("Nyílt labornap")).toBeInTheDocument();
    expect(within(tabla).getAllByRole("columnheader")).toHaveLength(7);
  });

  it("a nézetváltó gombok állapota akadálymentesen jelzett", async () => {
    megjelenit("/");
    expect(await screen.findByRole("button", { name: "Lista" })).toHaveAttribute("aria-pressed", "true");
  });
});
