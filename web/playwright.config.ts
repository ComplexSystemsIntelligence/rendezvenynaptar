/**
 * Végponttól végpontig tartó tesztek (12. modul): valódi böngésző, valódi API, valódi PostgreSQL.
 * Futtatás: `make e2e` (a tesztadatbázis a globalSetup-ban épül újra, mintaadatokkal).
 * Kevés, de a teljes folyamatot átfogó teszt – a részleteket az alsóbb szintek ellenőrzik.
 */
import { defineConfig, devices } from "@playwright/test";

const API_ENV = {
  ENV: "teszt",
  AUTH_MODE: "fejlesztoi",
  SECRET_KEY: "e2e-titok",
  DATABASE_URL: process.env.E2E_DATABASE_URL ?? "postgresql+psycopg://rendezveny:fejlesztoi-jelszo@localhost:5432/rendezveny_e2e",
  DOKUMENTUM_TAR: "/tmp/rendezveny-e2e-tar",
};

export default defineConfig({
  testDir: "./e2e",
  globalSetup: "./e2e/elokeszites.ts",
  fullyParallel: false, // egy közös adatbázis: a tesztek sorban futnak
  workers: 1,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? [["list"], ["html", { open: "never" }]] : "list",
  use: {
    baseURL: "http://localhost:4174",
    locale: "hu-HU",
    timezoneId: "Europe/Lisbon", // szándékosan nem budapesti: az időpontok a böngésző zónájától függetlenek (src/ido.ts)
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"], channel: process.env.PW_CHANNEL } }],
  webServer: [
    {
      command: "uv run uvicorn app.main:app --port 8000",
      cwd: "../api",
      url: "http://localhost:8000/api/health",
      env: API_ENV,
      reuseExistingServer: false,
      timeout: 60_000,
    },
    {
      command: "pnpm build && pnpm preview --port 4174 --strictPort",
      url: "http://localhost:4174",
      reuseExistingServer: false,
      timeout: 120_000,
    },
  ],
});
