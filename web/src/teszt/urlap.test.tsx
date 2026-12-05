/** Rendezvény-űrlap: REQ-002 (hiányzó mezők megnevezése), REQ-003, REQ-201, REQ-204, REQ-205; a szerver 422-es hibái a mezőknél. */
import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";
import { bejelentkezve, munkatars, problema, rendezveny, szerver, szervezo } from "./kezelok";
import { megjelenit } from "./megjelenit";
import { ellenoriz } from "../oldalak/RendezvenyUrlap";

async function kitolt() {
  await userEvent.type(screen.getByLabelText(/^Cím/), "Nyílt labornap");
  await userEvent.type(screen.getByLabelText(/^Kezdés/), "2027-05-10T10:00");
  await userEvent.type(screen.getByLabelText(/^Befejezés/), "2027-05-10T13:00");
  await userEvent.type(screen.getByLabelText(/^Helyszín/), "Egyetem u. 10.");
  await userEvent.selectOptions(screen.getByLabelText(/^Szervező egység/), "Informatikai Intézet");
  await userEvent.click(screen.getByRole("checkbox", { name: "Kultúra" }));
  await userEvent.click(screen.getByRole("checkbox", { name: "Sport" }));
  await userEvent.click(screen.getByRole("checkbox", { name: "Ajka" }));
  await userEvent.type(screen.getByLabelText("1. felelős neve"), "Szervező Szilvia");
  await userEvent.type(screen.getByLabelText("1. felelős e-mail-címe"), "szervezo@pelda.hu");
}

describe("rendezvény-űrlap", () => {
  it("REQ-002: üres beküldésnél megnevezi a hiányzó mezőket, és az összegzés kap fókuszt", async () => {
    szerver.use(bejelentkezve(szervezo));
    megjelenit("/rendezvenyek/uj");
    await userEvent.click(await screen.findByRole("button", { name: "Mentés piszkozatként" }));
    const osszegzo = screen.getByRole("alert");
    expect(osszegzo).toHaveFocus();
    for (const m of ["Cím", "Kezdés", "Befejezés", "Helyszín", "Szervező egység", "Téma", "Campus", "Felelősök"]) {
      expect(osszegzo).toHaveTextContent(m);
    }
    expect(screen.getByLabelText(/^Cím/)).toHaveAttribute("aria-invalid", "true");
  });

  it("AC-003a: azonos kezdés és befejezés hibás (kliensoldali ellenőrzés)", () => {
    const h = ellenoriz({ cim: "a", leiras: "", kezdes: "2027-05-10T10:00", befejezes: "2027-05-10T10:00", helyszin: "b",
      egyseg_id: "1", tema_idk: [1], campus_idk: [1], lathatosag: "nyilvanos", kiemelt: false, megjegyzes: "", felelosok: [{ nev: "x", email: "x@y.hu" }] });
    expect(h).toEqual({ befejezes: "a befejezésnek később kell lennie a kezdésnél" });
  });

  it("REQ-002: a szerver mezőnkénti hibája a mező mellett jelenik meg", async () => {
    szerver.use(bejelentkezve(szervezo), http.post("*/api/rendezvenyek", () =>
      problema(422, "A kérés hiányos vagy hibás adatot tartalmaz.", [{ mezo: "felelosok.0.email", uzenet: "érvénytelen e-mail-cím" }])));
    megjelenit("/rendezvenyek/uj");
    await screen.findByRole("option", { name: "Informatikai Intézet" });
    await screen.findByRole("checkbox", { name: "Sport" });
    await kitolt();
    await userEvent.click(screen.getByRole("button", { name: "Mentés piszkozatként" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Felelősök: érvénytelen e-mail-cím");
  });

  it("REQ-004, REQ-005: budapesti időponttal küld, mentés után az adatlapon a figyelmeztetés", async () => {
    let torzs: Record<string, unknown> = {};
    szerver.use(
      bejelentkezve(szervezo),
      http.post("*/api/rendezvenyek", async ({ request }) => {
        torzs = (await request.json()) as Record<string, unknown>;
        return HttpResponse.json(rendezveny({ figyelmeztetesek: ["Ütközés: ugyanezen a napon a kar kiemelt rendezvénye: Évnyitó"] }), { status: 201 });
      }),
      http.get("*/api/rendezvenyek/7", () => HttpResponse.json(rendezveny())),
    );
    megjelenit("/rendezvenyek/uj");
    await screen.findByRole("option", { name: "Informatikai Intézet" });
    await screen.findByRole("checkbox", { name: "Sport" });
    await kitolt();
    await userEvent.click(screen.getByRole("button", { name: "Mentés piszkozatként" }));
    expect(await screen.findByText(/Ütközés: ugyanezen a napon/)).toBeInTheDocument();
    expect(torzs.kezdes).toBe("2027-05-10T10:00:00+02:00");
    expect(torzs.egyseg_id).toBe(1);
    expect(torzs.tema_idk).toEqual([3, 5]); // REQ-204: tetszőleges kombináció
    expect(torzs.campus_idk).toEqual([2]); // REQ-205
  });

  it("AC-201a: szerepkör nélküli munkatárs bármely egység nevében felvehet rendezvényt", async () => {
    szerver.use(bejelentkezve(munkatars));
    megjelenit("/rendezvenyek/uj");
    await screen.findByRole("option", { name: "Informatikai Intézet" });
    expect(screen.getByRole("option", { name: /Gazdaságtudományi/ })).toBeInTheDocument();
  });

  it("AC-204a: téma és campus nélkül nem menthető, a hiány megnevezve", () => {
    const h = ellenoriz({ cim: "a", leiras: "", kezdes: "2027-05-10T10:00", befejezes: "2027-05-10T11:00", helyszin: "b",
      egyseg_id: "1", tema_idk: [], campus_idk: [], lathatosag: "nyilvanos", kiemelt: false, megjegyzes: "", felelosok: [{ nev: "x", email: "x@y.hu" }] });
    expect(h).toEqual({ tema_idk: "legalább egy témát válassz", campus_idk: "legalább egy campust válassz" });
  });
});
