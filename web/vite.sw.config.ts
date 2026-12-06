import { defineConfig } from "vite";

// A service worker (SPEC 005) önálló fájl a webhely gyökerében (dist/sw.js), hogy az egész webhelyre hasson.
// A gyorsítótár neve az építés idejéből képzett változat: új kiadásnál a régi gyorsítótár törlődik.
export default defineConfig({
  define: { __VERZIO__: JSON.stringify(new Date().toISOString().replace(/\D/g, "").slice(0, 14)) },
  build: {
    outDir: "dist",
    emptyOutDir: false,
    lib: { entry: "src/pwa/sw.ts", formats: ["es"], fileName: () => "sw.js" },
  },
});
