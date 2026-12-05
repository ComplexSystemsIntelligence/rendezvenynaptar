/**
 * NFR-02: automatikus akadálymentességi ellenőrzés (axe-core) a fő nézeteken – súlyos és kritikus hiba nem lehet.
 * A jsdom nem számol elrendezést, ezért a színkontrasztot itt nem lehet mérni: azt a 12. modul
 * böngészős (Playwright + axe) tesztje ellenőrzi.
 */
import { screen } from "@testing-library/react";
import axe from "axe-core";
import { describe, expect, it } from "vitest";
import { bejelentkezve, szerver, szervezo } from "./kezelok";
import { megjelenit } from "./megjelenit";

async function sulyosHibak(elem: Element) {
  const e = await axe.run(elem, { rules: { "color-contrast": { enabled: false } } });
  return e.violations.filter((v) => v.impact === "serious" || v.impact === "critical").map((v) => `${v.id}: ${v.help}`);
}

describe("NFR-02 akadálymentesség", () => {
  it("nyilvános naptár, lista", async () => {
    const { container } = megjelenit("/");
    await screen.findByRole("heading", { name: "Nyílt labornap" });
    expect(await sulyosHibak(container)).toEqual([]);
  });
  it("nyilvános naptár, havi nézet", async () => {
    const { container } = megjelenit("/?nezet=havi");
    await screen.findByRole("table");
    expect(await sulyosHibak(container)).toEqual([]);
  });
  it("rendezvény-űrlap hibákkal", async () => {
    szerver.use(bejelentkezve(szervezo));
    const { container } = megjelenit("/rendezvenyek/uj");
    (await screen.findByRole("button", { name: "Mentés piszkozatként" })).click();
    await screen.findByRole("alert");
    expect(await sulyosHibak(container)).toEqual([]);
  });
});
