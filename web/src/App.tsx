import { createBrowserRouter, Link, NavLink, Outlet, RouterProvider, type RouteObject } from "react-router";
import { AzonositasSzolgaltato, useAzonositas } from "./azonositas";
import { Belepes } from "./oldalak/Belepes";
import { Mediaigenyek } from "./oldalak/Mediaigenyek";
import { Naptar } from "./oldalak/Naptar";
import { Rendezveny } from "./oldalak/Rendezveny";
import { Rendezvenyeim } from "./oldalak/Rendezvenyeim";
import { RendezvenyUrlap } from "./oldalak/RendezvenyUrlap";

function Keret() {
  const { felhasznalo, van } = useAzonositas();
  return (
    <>
      <a className="ugras" href="#tartalom">Ugrás a tartalomra</a>
      <header className="fejlec">
        <Link to="/" className="nev">Pannon Egyetem · Rendezvénynaptár</Link>
        <nav aria-label="Fő menü">
          <NavLink to="/" end>Naptár</NavLink>
          {felhasznalo && <NavLink to="/rendezvenyek" end>Rendezvények</NavLink>}
          {van("jovahagyo") && <NavLink to="/jovahagyas">Jóváhagyás</NavLink>}
          {van("kommunikacio") && <NavLink to="/media">Médiaigények</NavLink>}
          {felhasznalo ? <span className="felhasznalo">{felhasznalo.nev}</span> : <NavLink to="/belepes">Bejelentkezés</NavLink>}
        </nav>
      </header>
      <main id="tartalom" tabIndex={-1}>
        <Outlet />
      </main>
    </>
  );
}

export const utvonalak: RouteObject[] = [
  {
    element: <Keret />,
    children: [
      { path: "/", element: <Naptar /> },
      { path: "/belepes", element: <Belepes /> },
      { path: "/rendezvenyek", element: <Rendezvenyeim /> },
      { path: "/rendezvenyek/uj", element: <RendezvenyUrlap /> },
      { path: "/rendezvenyek/:id", element: <Rendezveny /> },
      { path: "/rendezvenyek/:id/szerkesztes", element: <RendezvenyUrlap /> },
      { path: "/jovahagyas", element: <Rendezvenyeim jovahagyoi /> },
      { path: "/media", element: <Mediaigenyek /> },
      { path: "*", element: <p>Nincs ilyen oldal. <Link to="/">Vissza a naptárhoz</Link></p> },
    ],
  },
];

export default function App() {
  return (
    <AzonositasSzolgaltato>
      <RouterProvider router={createBrowserRouter(utvonalak)} />
    </AzonositasSzolgaltato>
  );
}
