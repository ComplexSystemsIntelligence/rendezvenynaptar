import { act, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { HalozatJelzo } from "./HalozatJelzo";

describe("HalozatJelzo (REQ-402)", () => {
  it("hálózat nélkül szövegesen jelez, visszatéréskor eltűnik", () => {
    render(<HalozatJelzo />);
    const allapot = screen.getByRole("status");
    expect(allapot).toHaveTextContent("");
    act(() => {
      window.dispatchEvent(new Event("offline"));
    });
    expect(allapot).toHaveTextContent(/Nincs hálózati kapcsolat/);
    act(() => {
      window.dispatchEvent(new Event("online"));
    });
    expect(allapot).toHaveTextContent("");
  });
});
