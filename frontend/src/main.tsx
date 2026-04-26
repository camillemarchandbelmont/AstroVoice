import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./index.css";
import App from "./App";
import ComponentPlayground from "./dev/ComponentPlayground";

const isDev = window.location.pathname === "/dev";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    {isDev ? <ComponentPlayground /> : <App />}
  </StrictMode>
);
