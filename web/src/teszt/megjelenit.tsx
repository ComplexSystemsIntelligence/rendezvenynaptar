import { render } from "@testing-library/react";
import { createMemoryRouter, RouterProvider } from "react-router";
import { utvonalak } from "../App";
import { AzonositasSzolgaltato } from "../azonositas";

/** Az alkalmazás egy adott útvonalon, a valódi útvonaltáblával. */
export function megjelenit(utvonal: string) {
  const router = createMemoryRouter(utvonalak, { initialEntries: [utvonal] });
  return { router, ...render(<AzonositasSzolgaltato><RouterProvider router={router} /></AzonositasSzolgaltato>) };
}
