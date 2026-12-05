/** SPEC 002, REQ-110: beágyazható naptár (egyedi HTML-elem, árnyék-DOM). */
import { waitFor } from "@testing-library/react";
import axe from "axe-core";
import { http, HttpResponse } from "msw";
import { afterEach, describe, expect, it } from "vitest";
import "../widget/rn-naptar";
import { nyilvanos, szerver } from "./kezelok";

afterEach(() => document.body.replaceChildren());

function beagyaz(attr: Record<string, string>) {
  const el = document.createElement("rn-naptar");
  Object.entries(attr).forEach(([k, v]) => el.setAttribute(k, v));
  document.body.append(el);
  return el.shadowRoot!;
}

describe("REQ-110 beágyazható naptár", () => {
  it("a darabszámnyi rendezvényt mutatja, a lemondottat „Elmarad” jelöléssel", async () => {
    const gyoker = beagyaz({ api: location.origin, darab: "2" });
    await waitFor(() => expect(gyoker.querySelectorAll("li")).toHaveLength(2));
    expect(gyoker.textContent).toContain("Nyílt labornap");
    expect(gyoker.querySelector("del")?.textContent).toBe("Pénzügyi kerekasztal");
    expect(gyoker.textContent).toContain("Elmarad");
  });

  it("az egység szerinti szűrést a nyilvános API-ra bízza", async () => {
    let kert = "";
    szerver.use(http.get("*/api/public/events", ({ request }) => {
      kert = new URL(request.url).searchParams.get("egyseg") ?? "";
      return HttpResponse.json(nyilvanos.filter((e) => String(e.egyseg.id) === kert));
    }));
    const gyoker = beagyaz({ api: location.origin, egyseg: "2" });
    await waitFor(() => expect(gyoker.querySelectorAll("li")).toHaveLength(1));
    expect(kert).toBe("2");
  });

  it("REQ-206: a tema és a campus attribútum vesszős listája ismételt paraméterként megy az API-nak", async () => {
    let kert: URLSearchParams = new URLSearchParams();
    szerver.use(http.get("*/api/public/events", ({ request }) => {
      kert = new URL(request.url).searchParams;
      const temak = kert.getAll("tema").map(Number);
      return HttpResponse.json(nyilvanos.filter((e) => e.temak.some((t) => temak.includes(t.id))));
    }));
    const gyoker = beagyaz({ api: location.origin, tema: "4, 5", campus: "1,x" });
    await waitFor(() => expect(gyoker.querySelectorAll("li")).toHaveLength(1));
    expect(kert.getAll("tema")).toEqual(["4", "5"]);
    expect(kert.getAll("campus")).toEqual(["1"]); // a nem szám értéket eldobja
    expect(gyoker.textContent).toContain("Nyílt labornap");
    expect(gyoker.textContent).toContain("(Veszprém)");
  });

  it("a rendezvény címét szövegként jeleníti meg (nincs HTML-befecskendezés)", async () => {
    szerver.use(http.get("*/api/public/events", () =>
      HttpResponse.json([{ ...nyilvanos[0], cim: '<img src=x onerror="alert(1)">' }])));
    const gyoker = beagyaz({ api: location.origin });
    await waitFor(() => expect(gyoker.querySelector("li")).not.toBeNull());
    expect(gyoker.querySelector("img")).toBeNull();
  });

  it("hibánál szöveges üzenet, és a befogadó oldal nem törik el", async () => {
    szerver.use(http.get("*/api/public/events", () => new HttpResponse(null, { status: 503 })));
    const gyoker = beagyaz({ api: location.origin });
    await waitFor(() => expect(gyoker.querySelector("[role=alert]")).not.toBeNull());
  });

  it("NFR-02: akadálymentességi ellenőrzés az árnyék-DOM-ban", async () => {
    const gyoker = beagyaz({ api: location.origin });
    await waitFor(() => expect(gyoker.querySelectorAll("li").length).toBeGreaterThan(0));
    const e = await axe.run(document.body, { rules: { "color-contrast": { enabled: false } } });
    expect(e.violations.filter((v) => v.impact === "serious" || v.impact === "critical")).toEqual([]);
  });
});
