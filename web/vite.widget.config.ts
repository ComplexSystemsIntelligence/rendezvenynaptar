import { defineConfig } from "vite";

// A beágyazható naptár önálló, egyetlen fájl (dist/widget/rn-naptar.js), React nélkül.
export default defineConfig({
  build: {
    outDir: "dist/widget",
    emptyOutDir: true,
    lib: { entry: "src/widget/rn-naptar.ts", formats: ["es"], fileName: () => "rn-naptar.js" },
  },
});
