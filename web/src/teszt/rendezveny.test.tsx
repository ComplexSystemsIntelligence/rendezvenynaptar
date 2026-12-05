/** Adatlap közös karbantartás mellett: közzététel, visszavonás, lemondás, dokumentumok, napló (REQ-201…207, REQ-027). */
import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";
import { bejelentkezve, munkatars, problema, rendezveny, szerver } from "./kezelok";
import { megjelenit } from "./megjelenit";

const adatlap = (r = rendezveny()) => http.get("*/api/rendezvenyek/7", () => HttpResponse.json(r));

describe("rendezvény adatlapja", () => {
  it("AC-203a: szerepkör nélküli munkatárs is közzéteheti, jóváhagyás nélkül", async () => {
    szerver.use(bejelentkezve(munkatars), adatlap(),
      http.post("*/api/rendezvenyek/7/kozzetetel", () =>
        HttpResponse.json(rendezveny({ allapot: "kozzetett", kozzetette: "Munkatárs Mária", kozzeteve: "2026-12-05T10:00:00+01:00" }))));
    megjelenit("/rendezvenyek/7");
    expect(await screen.findByRole("link", { name: "Szerkesztés" })).toBeInTheDocument();
    expect(screen.getByText(/jóváhagyásra nincs szükség/)).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Közzététel" }));
    expect(await screen.findByText("Az új állapot: Közzétéve.")).toBeInTheDocument();
    expect(screen.getByText(/Munkatárs Mária, 2026\. december 5\./)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Közzététel visszavonása" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Szerkesztés" })).toBeInTheDocument();
  });

  it("REQ-204, REQ-205: a témák és a campusok az adatlapon", async () => {
    szerver.use(bejelentkezve(munkatars), adatlap());
    megjelenit("/rendezvenyek/7");
    expect(await screen.findByText("Tudomány")).toBeInTheDocument();
    expect(screen.getByText("Egyetem u. 10. (Veszprém)")).toBeInTheDocument();
  });

  it("409: a szerver elutasítását a felület szövegesen megmutatja", async () => {
    szerver.use(bejelentkezve(munkatars), adatlap(),
      http.post("*/api/rendezvenyek/7/kozzetetel", () => problema(409, "„kozzetetel” nem megengedett „kozzetett” állapotban")));
    megjelenit("/rendezvenyek/7");
    await userEvent.click(await screen.findByRole("button", { name: "Közzététel" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("nem megengedett");
  });

  it("REQ-027: a lemondás megerősítést kér, és a következményt elmondja", async () => {
    szerver.use(bejelentkezve(munkatars), adatlap(rendezveny({ allapot: "kozzetett" })));
    megjelenit("/rendezvenyek/7");
    await userEvent.click(await screen.findByRole("button", { name: "Lemondás…" }));
    expect(screen.getByRole("group", { name: "Lemondás megerősítése" })).toHaveTextContent("Elmarad");
  });

  it("lemondott rendezvénynél nincs szerkesztés, közzététel és feltöltés", async () => {
    szerver.use(bejelentkezve(munkatars), adatlap(rendezveny({ allapot: "lemondott" })));
    megjelenit("/rendezvenyek/7");
    await screen.findByRole("heading", { name: /Nyílt labornap/ });
    expect(screen.queryByRole("link", { name: "Szerkesztés" })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Közzététel|Lemondás/ })).not.toBeInTheDocument();
    expect(screen.queryByRole("form", { name: "Háttérdokumentum feltöltése" })).not.toBeInTheDocument();
  });

  it("REQ-207: dokumentum feltöltése multipart kéréssel, a lista frissül", async () => {
    let fajlnev = "";
    let feltoltve = false;
    const dok = { id: 3, fajlnev: "program.pdf", tipus: "application/pdf", meret: 2048,
      feltoltve: "2026-12-05T10:00:00+01:00", feltoltotte: "Munkatárs Mária" };
    szerver.use(bejelentkezve(munkatars),
      http.get("*/api/rendezvenyek/7", () => HttpResponse.json(rendezveny({ dokumentumok: feltoltve ? [dok] : [] }))),
      http.post("*/api/rendezvenyek/7/dokumentumok", async ({ request }) => {
        const f = (await request.formData()).get("fajl");
        // A jsdom File-ja és a Node fetch-e között a fájlnév elvész („blob”); a böngészőben megmarad.
        // Itt azt ellenőrizzük, hogy a „fajl” mezőben bináris tartalom érkezik.
        fajlnev = f && typeof f !== "string" ? await (f as Blob).text() : "";
        feltoltve = true;
        return HttpResponse.json(dok, { status: 201 });
      }));
    megjelenit("/rendezvenyek/7");
    expect(await screen.findByText("Nincs háttérdokumentum.")).toBeInTheDocument();
    const urlap = screen.getByRole("form", { name: "Háttérdokumentum feltöltése" });
    await userEvent.upload(within(urlap).getByLabelText(/^Fájl/), new File(["%PDF-1.7"], "program.pdf", { type: "application/pdf" }));
    await userEvent.click(within(urlap).getByRole("button", { name: "Feltöltés" }));
    expect(await screen.findByRole("link", { name: "program.pdf" })).toHaveAttribute("href", "/api/dokumentumok/3");
    expect(fajlnev).toBe("%PDF-1.7");
    expect(screen.getByText(/2 kB; feltöltötte Munkatárs Mária/)).toBeInTheDocument();
  });

  it("AC-207b: a szerver elutasításának oka a fájlmező mellett jelenik meg", async () => {
    szerver.use(bejelentkezve(munkatars), adatlap(),
      http.post("*/api/rendezvenyek/7/dokumentumok", () =>
        problema(422, "A fájl nem tölthető fel.", [{ mezo: "fajl", uzenet: "legfeljebb 20 MB lehet" }])));
    megjelenit("/rendezvenyek/7");
    const urlap = await screen.findByRole("form", { name: "Háttérdokumentum feltöltése" });
    await userEvent.upload(within(urlap).getByLabelText(/^Fájl/), new File(["x"], "nagy.pdf", { type: "application/pdf" }));
    await userEvent.click(within(urlap).getByRole("button", { name: "Feltöltés" }));
    expect(await within(urlap).findByText("legfeljebb 20 MB lehet")).toBeInTheDocument();
  });

  it("AC-202a: a napló a módosított mezőket is megnevezi", async () => {
    szerver.use(bejelentkezve(munkatars), adatlap(),
      http.get("*/api/rendezvenyek/7/naplo", () => HttpResponse.json([
        { idopont: "2026-12-05T10:00:00+01:00", felhasznalo: "Szervező Szilvia", regi_allapot: "piszkozat", uj_allapot: "kozzetett", mezok: null, megjegyzes: null },
        { idopont: "2026-12-05T11:00:00+01:00", felhasznalo: "GTK Gábor", regi_allapot: "kozzetett", uj_allapot: "kozzetett", mezok: ["helyszin", "tema_idk"], megjegyzes: null },
      ])));
    megjelenit("/rendezvenyek/7");
    await userEvent.click(await screen.findByRole("button", { name: "Napló megjelenítése" }));
    expect(await screen.findByText(/Szervező Szilvia – Piszkozat → Közzétéve/)).toBeInTheDocument();
    expect(screen.getByText(/GTK Gábor – módosította: helyszín, témák/)).toBeInTheDocument();
  });
});
