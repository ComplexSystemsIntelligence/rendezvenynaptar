import { describe, expect, it } from "vitest";
import { biztonsagiFejlecek } from "../vite.config";

describe("biztonsági fejlécek (REQ-501, AC-501a, docs/biztonsag.md)", () => {
  const f = biztonsagiFejlecek();
  it("a CSP csak saját forrást enged, beágyazást és bővítményt tilt", () => {
    const csp = f["Content-Security-Policy"];
    expect(csp).toContain("default-src 'self'");
    expect(csp).toContain("script-src 'self'");
    expect(csp).toContain("frame-ancestors 'none'");
    expect(csp).toContain("object-src 'none'");
    expect(csp).not.toMatch(/unsafe-inline|unsafe-eval|\*/);
  });
  it("a többi fejléc is megvan", () => {
    expect(Object.keys(f).sort()).toEqual([
      "Content-Security-Policy",
      "Cross-Origin-Opener-Policy",
      "Permissions-Policy",
      "Referrer-Policy",
      "Strict-Transport-Security",
      "X-Content-Type-Options",
    ]);
  });
});
