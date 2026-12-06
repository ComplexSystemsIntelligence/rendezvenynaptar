import { describe, expect, it, vi } from "vitest";
import { strategia, valasz, type Tar } from "./strategia";

const E = "https://naptar.example";
const u = (ut: string) => new URL(E + ut);

describe("strategia (REQ-401, REQ-402, NFR-03)", () => {
  it("az oldalnavigáció hálózat előbb, index.html tartalékkal", () => {
    expect(strategia(u("/rendezvenyek/5"), "GET", "navigate", E)).toBe("oldal");
  });
  it("a hashelt fájlok gyorsítótárból", () => {
    expect(strategia(u("/assets/index-a1b2.js"), "GET", "no-cors", E)).toBe("gyorsitotar-elobb");
  });
  it("a nyilvános lista, témák, campusok hálózat előbb", () => {
    for (const ut of ["/api/public/events", "/api/public/temak", "/api/public/campusok"])
      expect(strategia(u(ut), "GET", "cors", E)).toBe("halozat-elobb");
  });
  it("bejelentkezett vagy módosító kérés, idegen eredet: nem nyúl hozzá", () => {
    expect(strategia(u("/api/rendezvenyek"), "GET", "cors", E)).toBeNull();
    expect(strategia(u("/api/auth/en"), "GET", "cors", E)).toBeNull();
    expect(strategia(u("/api/public/push-feliratkozasok"), "POST", "cors", E)).toBeNull();
    expect(strategia(u("/api/public/events.ics"), "GET", "cors", E)).toBeNull();
    expect(strategia(new URL("https://mas.example/assets/x.js"), "GET", "cors", E)).toBeNull();
  });
});

function tar(kezdo: Record<string, string> = {}): Tar & { tartalom: Map<string, string> } {
  const tartalom = new Map(Object.entries(kezdo));
  const kulcs = (k: Request | string) => (typeof k === "string" ? k : new URL(k.url).pathname);
  return {
    tartalom,
    async match(k) {
      const v = tartalom.get(kulcs(k));
      return v === undefined ? undefined : new Response(v);
    },
    async put(k, v) {
      tartalom.set(kulcs(k), await v.text());
    },
  };
}

describe("valasz", () => {
  it("hálózat előbb: friss válasz és mentés; hálózat nélkül a mentett", async () => {
    const t = tar();
    const k = new Request(E + "/api/public/events");
    const r = await valasz("halozat-elobb", k, t, async () => new Response("[1]"));
    expect(await r.text()).toBe("[1]");
    const offline = await valasz("halozat-elobb", k, t, () => Promise.reject(new TypeError("offline")));
    expect(await offline.text()).toBe("[1]");
  });
  it("hálózat nélkül, mentés nélkül a hiba továbbmegy", async () => {
    await expect(
      valasz("halozat-elobb", new Request(E + "/api/public/temak"), tar(), () => Promise.reject(new TypeError("x"))),
    ).rejects.toThrow("x");
  });
  it("oldal: offline az index.html jön", async () => {
    const r = await valasz("oldal", new Request(E + "/rendezvenyek/3"), tar({ "/index.html": "<html>" }), () =>
      Promise.reject(new TypeError("offline")),
    );
    expect(await r.text()).toBe("<html>");
  });
  it("gyorsítótár előbb: meglévőnél nem kér hálózatot; hibás választ nem ment", async () => {
    const halozat = vi.fn(async () => new Response("uj"));
    const r = await valasz("gyorsitotar-elobb", new Request(E + "/assets/a.js"), tar({ "/assets/a.js": "regi" }), halozat);
    expect(await r.text()).toBe("regi");
    expect(halozat).not.toHaveBeenCalled();
    const t = tar();
    await valasz("gyorsitotar-elobb", new Request(E + "/assets/b.js"), t, async () => new Response("", { status: 404 }));
    expect(t.tartalom.size).toBe(0);
  });
});
