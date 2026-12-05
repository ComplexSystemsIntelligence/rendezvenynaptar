import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterAll, afterEach, beforeAll } from "vitest";
import { szerver } from "./kezelok";

beforeAll(() => szerver.listen({ onUnhandledFrame: "error" }));
afterEach(() => {
  cleanup();
  szerver.resetHandlers();
});
afterAll(() => szerver.close());
