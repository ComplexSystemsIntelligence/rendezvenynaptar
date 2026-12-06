import { idopont } from "./ido";

describe("idopont", () => {
  it("Europe/Budapest zónában ír, az eszköz zónájától függetlenül", () => {
    // 2027. május 10. 08:00 UTC = 10:00 Budapesten (nyári idő)
    expect(idopont("2027-05-10T08:00:00Z")).toContain("10:00");
    expect(idopont("2027-05-10T08:00:00Z")).toContain("2027");
  });
});
