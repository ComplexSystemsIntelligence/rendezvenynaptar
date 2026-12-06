import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import "./index.css";
import { swRegisztral } from "./pwa/regisztral";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);

swRegisztral(); // SPEC 005: telepíthető alkalmazás, offline olvasás
