/**
 * A rendszer egészének legfontosabb útjai (REQ-201, REQ-203, REQ-206, REQ-207, REQ-202, REQ-027).
 * Csak felhasználói szerep, címke és szöveg alapján keresünk elemet – CSS-osztály és belső azonosító
 * nélkül –, így a teszt a felület átrendezését kibírja, a viselkedés változását nem.
 */
import { expect, test, type Page } from "@playwright/test";

// A nyilvános lista alapértelmezésben a következő 92 napot mutatja: a próbarendezvény két hét múlva van.
const NAP = new Date(Date.now() + 14 * 86_400_000).toISOString().slice(0, 10);

async function belep(page: Page, nev: RegExp) {
  await page.goto("/belepes");
  await page.getByRole("button", { name: nev }).click();
  await expect(page.getByRole("link", { name: "Új rendezvény" })).toBeVisible();
}

test("AC-201a, AC-203a, AC-206a: szerepkör nélküli munkatárs felvesz és közzétesz, a látogató szűrve látja", async ({ page, browser }) => {
  await belep(page, /Munkatárs Márton/);
  await page.getByRole("link", { name: "Új rendezvény" }).click();
  await page.getByLabel(/^Cím/).fill("E2E futónap");
  await page.getByLabel(/^Kezdés/).fill(`${NAP}T16:00`);
  await page.getByLabel(/^Befejezés/).fill(`${NAP}T19:00`);
  await page.getByLabel(/^Helyszín/).fill("Egyetemi sportpálya");
  await page.getByRole("checkbox", { name: "Nagykanizsa" }).check();
  await page.getByRole("checkbox", { name: "Sport" }).check();
  await page.getByLabel(/^Szervező egység/).selectOption({ label: "Gazdaságtudományi Kar Dékáni Hivatal" });
  await page.getByLabel("1. felelős neve").fill("Munkatárs Márton");
  await page.getByLabel("1. felelős e-mail-címe").fill("munkatars@pelda.hu");
  await page.getByRole("button", { name: "Mentés piszkozatként" }).click();
  await page.getByRole("button", { name: "Közzététel" }).click();
  await expect(page.getByText("Az új állapot: Közzétéve.")).toBeVisible();

  // A látogató: új, bejelentkezés nélküli böngészőkörnyezet
  const latogato = await (await browser.newContext({ locale: "hu-HU" })).newPage();
  await latogato.goto("/");
  await latogato.getByLabel("Téma", { exact: true }).selectOption({ label: "Sport" });
  await latogato.getByLabel("Campus", { exact: true }).selectOption({ label: "Nagykanizsa" });
  await expect(latogato.getByRole("heading", { name: "E2E futónap" })).toBeVisible();
  const esemeny = latogato.getByRole("article", { name: "E2E futónap" });
  await expect(esemeny.locator(`time[datetime^="${NAP}T16:00"]`)).toContainText("16:00"); // budapesti idő Lisszabonból is
  await latogato.getByLabel("Campus", { exact: true }).selectOption({ label: "Ajka" });
  await expect(latogato.getByRole("heading", { name: "E2E futónap" })).toHaveCount(0);
});

test("AC-202a, REQ-207: más munkatárs módosít és dokumentumot tölt fel; a napló pontos", async ({ page }) => {
  await belep(page, /GTK Gábor/);
  await page.getByRole("link", { name: "Rendezvények" }).click();
  await page.getByRole("link", { name: "E2E futónap" }).click();
  await page.getByRole("link", { name: "Szerkesztés" }).click();
  await expect(page.getByLabel(/^Cím/)).toHaveValue("E2E futónap");
  await page.getByLabel(/^Helyszín/).fill("Egyetemi sportpálya, futókör");
  await page.getByRole("button", { name: "Mentés", exact: true }).click();

  const urlap = page.getByRole("form", { name: "Háttérdokumentum feltöltése" });
  await urlap.getByLabel(/^Fájl/).setInputFiles({ name: "program.pdf", mimeType: "application/pdf", buffer: Buffer.from("%PDF-1.7\nprogram") });
  await urlap.getByRole("button", { name: "Feltöltés" }).click();
  await expect(page.getByRole("link", { name: "program.pdf" })).toBeVisible();

  await urlap.getByLabel(/^Fájl/).setInputFiles({ name: "virus.pdf", mimeType: "application/pdf", buffer: Buffer.from("MZ\x90\x00") });
  await urlap.getByRole("button", { name: "Feltöltés" }).click();
  await expect(urlap.getByText("a fájl tartalma nem felel meg a kiterjesztésének")).toBeVisible();

  await page.getByRole("button", { name: "Napló megjelenítése" }).click();
  await expect(page.getByText(/GTK Gábor – módosította: helyszín$/)).toBeVisible();
  await expect(page.getByText(/feltöltve: program\.pdf/)).toBeVisible();
});

test("REQ-027: a lemondott rendezvény a nyilvános naptárban „Elmarad” jelöléssel marad", async ({ page, browser }) => {
  await belep(page, /Szervező Szilvia/);
  await page.getByRole("link", { name: "Rendezvények" }).click();
  await page.getByRole("link", { name: "E2E futónap" }).click();
  await page.getByRole("button", { name: "Lemondás…" }).click();
  await page.getByRole("button", { name: "Igen, lemondom" }).click();
  await expect(page.getByText("Az új állapot: Lemondva.")).toBeVisible();

  const latogato = await (await browser.newContext()).newPage();
  await latogato.goto("/");
  const cim = latogato.getByRole("heading", { name: /E2E futónap/ });
  await expect(cim.getByText("Elmarad")).toBeVisible();
});
