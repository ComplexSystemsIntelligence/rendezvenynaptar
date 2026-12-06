/**
 * PWA (SPEC 005, REQ-401, REQ-402): telepíthetőség feltételei és a nyilvános naptár olvasása hálózat nélkül.
 */
import { expect, test } from "@playwright/test";

test("REQ-401: a manifest és a service worker elérhető, a service worker átveszi az oldalt", async ({ page }) => {
  const manifest = await (await page.request.get("/manifest.webmanifest")).json();
  expect(manifest).toMatchObject({ lang: "hu", display: "standalone", start_url: "/" });
  expect(manifest.icons.map((i: { sizes: string }) => i.sizes)).toEqual(expect.arrayContaining(["192x192", "512x512"]));
  await page.goto("/");
  const allapot = await page.evaluate(async () => (await navigator.serviceWorker.ready).active?.state);
  expect(allapot).toBe("activated");
});

test("REQ-402: hálózat nélkül is látszik a legutóbb betöltött nyilvános naptár, szöveges jelzéssel", async ({
  page,
  context,
}) => {
  await page.goto("/");
  await page.evaluate(async () => {
    await navigator.serviceWorker.ready;
  });
  await page.reload(); // most már a service worker szolgálja ki, és elmenti a nyilvános listát
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  const elsoCim = await page.getByRole("article").first().getByRole("heading").textContent();

  await context.setOffline(true);
  await page.reload();
  await expect(page.getByRole("article").first().getByRole("heading")).toHaveText(elsoCim ?? "");
  await expect(page.getByRole("status").filter({ hasText: "Nincs hálózati kapcsolat" })).toBeVisible();
  await context.setOffline(false);
});
