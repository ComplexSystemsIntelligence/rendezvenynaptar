/** A végponttól végpontig tartó tesztek adatbázisa: üres séma, a legfrissebb migráció, mintaadatok. */
import { execFileSync } from "node:child_process";

export default function elokeszites() {
  const env = {
    ...process.env,
    DATABASE_URL: process.env.E2E_DATABASE_URL ?? "postgresql+psycopg://rendezveny:fejlesztoi-jelszo@localhost:5432/rendezveny_e2e",
    ENV: "teszt",
  };
  const uv = (...args: string[]) => execFileSync("uv", ["run", ...args], { cwd: "../api", env, stdio: "inherit" });
  uv("alembic", "downgrade", "base");
  uv("alembic", "upgrade", "head");
  uv("python", "-m", "app.mintaadatok");
}
