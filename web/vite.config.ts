import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react()],
  // Fejlesztésben a backend ugyanarról a címről látszik, így a munkamenet-süti működik (ADR-0003).
  server: { proxy: { "/api": "http://localhost:8000" } },
  test: {
    environment: "jsdom",
    include: ["src/**/*.test.{ts,tsx}"], // a web/e2e Playwright-tesztjei nem a Vitesthez tartoznak
    setupFiles: ["./src/teszt/beallitas.ts"],
    globals: false,
  },
});
