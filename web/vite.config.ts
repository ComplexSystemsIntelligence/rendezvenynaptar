import react from "@vitejs/plugin-react";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { defineConfig } from "vitest/config";

// A biztonsági fejlécek egy helyen élnek (biztonsag.conf, az nginx használja); a preview-szerver – és így a
// Playwright-tesztek – ugyanezekkel futnak, így kiderül, ha a CSP eltöri a felületet (13. modul).
export function biztonsagiFejlecek(): Record<string, string> {
  const sorok = readFileSync(resolve(__dirname, "biztonsag.conf"), "utf8").split("\n");
  return Object.fromEntries(
    sorok
      .map((s) => s.match(/^add_header ([\w-]+) "([^"]+)" always;$/))
      .filter((m): m is RegExpMatchArray => m !== null)
      .map((m) => [m[1], m[2]]),
  );
}

export default defineConfig({
  plugins: [react()],
  // Fejlesztésben a backend ugyanarról a címről látszik, így a munkamenet-süti működik (ADR-0003).
  server: { proxy: { "/api": "http://localhost:8000" } },
  preview: { headers: biztonsagiFejlecek() },
  test: {
    environment: "jsdom",
    include: ["src/**/*.test.{ts,tsx}"], // a web/e2e Playwright-tesztjei nem a Vitesthez tartoznak
    setupFiles: ["./src/teszt/beallitas.ts"],
    globals: false,
  },
});
