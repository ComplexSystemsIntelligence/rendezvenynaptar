/** REQ-004: időpontok Europe/Budapest zónában, a böngésző időzónájától függetlenül. */
import { describe, expect, it } from "vitest";
import { budapestiIso, falidoMezo, megjelenit, napKulcs } from "../ido";

describe("REQ-004 időzóna", () => {
  it("télen +01:00, nyáron +02:00", () => {
    expect(budapestiIso("2027-01-15T10:00")).toBe("2027-01-15T10:00:00+01:00");
    expect(budapestiIso("2027-07-15T10:00")).toBe("2027-07-15T10:00:00+02:00");
  });
  it("AC-004a: az időszámítás-váltás napján 10:00 már nyári idő", () => {
    expect(budapestiIso("2027-03-28T10:00")).toBe("2027-03-28T10:00:00+02:00");
    expect(budapestiIso("2027-03-28T01:30")).toBe("2027-03-28T01:30:00+01:00");
  });
  it("oda-vissza alakítás a datetime-local mezőhöz", () => {
    expect(falidoMezo("2027-03-28T08:00:00Z")).toBe("2027-03-28T10:00");
    expect(falidoMezo(budapestiIso("2027-10-31T18:45"))).toBe("2027-10-31T18:45");
  });
  it("a nap budapesti idő szerint számít (késő esti UTC már másnap)", () => {
    expect(napKulcs("2027-05-10T23:30:00Z")).toBe("2027-05-11");
  });
  it("magyar megjelenítés", () => {
    expect(megjelenit("2027-05-10T08:00:00Z")).toMatch(/2027\. május 10\..*10:00/);
  });
});
