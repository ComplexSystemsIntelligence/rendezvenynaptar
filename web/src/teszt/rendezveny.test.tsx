/** Adatlap: műveletek szerepkör és állapot szerint (REQ-020…025, REQ-027). */
import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";
import { bejelentkezve, jovahagyo, masJovahagyo, problema, rendezveny, szerver, szervezo } from "./kezelok";
import { megjelenit } from "./megjelenit";

const adatlap = (r = rendezveny()) => http.get("*/api/rendezvenyek/7", () => HttpResponse.json(r));

describe("rendezvény adatlapja", () => {
  it("REQ-020: a szervező piszkozatnál szerkeszthet és beküldhet; beküldés után új állapot", async () => {
    szerver.use(bejelentkezve(szervezo), adatlap(),
      http.post("*/api/rendezvenyek/7/bekuldes", () => HttpResponse.json(rendezveny({ allapot: "bekuldott" }))));
    megjelenit("/rendezvenyek/7");
    expect(await screen.findByRole("link", { name: "Szerkesztés" })).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Beküldés jóváhagyásra" }));
    expect(await screen.findByText("Az új állapot: Jóváhagyásra vár.")).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Szerkesztés" })).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Beküldés visszavonása" })).toBeInTheDocument();
  });

  it("REQ-025: a másik egység jóváhagyója nem lát jóváhagyó gombot", async () => {
    szerver.use(bejelentkezve(masJovahagyo), adatlap(rendezveny({ allapot: "bekuldott" })));
    megjelenit("/rendezvenyek/7");
    await screen.findByRole("heading", { name: /Nyílt labornap/ });
    expect(screen.queryByRole("button", { name: "Jóváhagyás" })).not.toBeInTheDocument();
  });

  it("AC-024a: indoklás nélkül a visszaküldés el sem indul", async () => {
    let hivas = 0;
    szerver.use(bejelentkezve(jovahagyo), adatlap(rendezveny({ allapot: "bekuldott" })),
      http.post("*/api/rendezvenyek/7/visszakuldes", () => { hivas++; return HttpResponse.json(rendezveny()); }));
    megjelenit("/rendezvenyek/7");
    await userEvent.click(await screen.findByRole("button", { name: "Visszaküldés…" }));
    await userEvent.click(screen.getByRole("button", { name: "Visszaküldés a szervezőnek" }));
    expect(screen.getByText(/indoklás kell/)).toBeInTheDocument();
    expect(screen.getByLabelText(/A visszaküldés indoklása/)).toHaveAttribute("aria-invalid", "true");
    expect(hivas).toBe(0);
  });

  it("REQ-024: indoklással visszaküldve a szervező látja az indoklást", async () => {
    szerver.use(bejelentkezve(jovahagyo), adatlap(rendezveny({ allapot: "bekuldott" })),
      http.post("*/api/rendezvenyek/7/visszakuldes", () =>
        HttpResponse.json(rendezveny({ allapot: "visszakuldott", visszakuldes_indoklasa: "Pontos terem kell." }))));
    megjelenit("/rendezvenyek/7");
    await userEvent.click(await screen.findByRole("button", { name: "Visszaküldés…" }));
    await userEvent.type(screen.getByLabelText(/A visszaküldés indoklása/), "Pontos terem kell.");
    await userEvent.click(screen.getByRole("button", { name: "Visszaküldés a szervezőnek" }));
    expect(await screen.findByText("Pontos terem kell.")).toBeInTheDocument();
  });

  it("409: a szerver elutasítását a felület szövegesen megmutatja", async () => {
    szerver.use(bejelentkezve(jovahagyo), adatlap(rendezveny({ allapot: "bekuldott" })),
      http.post("*/api/rendezvenyek/7/jovahagyas", () => problema(409, "„jovahagyas” nem megengedett „visszakuldott” állapotban")));
    megjelenit("/rendezvenyek/7");
    await userEvent.click(await screen.findByRole("button", { name: "Jóváhagyás" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("nem megengedett");
  });

  it("REQ-027: a lemondás megerősítést kér, és a következményt elmondja", async () => {
    szerver.use(bejelentkezve(szervezo), adatlap(rendezveny({ allapot: "jovahagyott" })));
    megjelenit("/rendezvenyek/7");
    await userEvent.click(await screen.findByRole("button", { name: "Lemondás…" }));
    expect(screen.getByRole("group", { name: "Lemondás megerősítése" })).toHaveTextContent("Elmarad");
  });
});
