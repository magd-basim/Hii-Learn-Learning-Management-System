
import React from "react";
import ReactDOM from "react-dom/client";

import AppMB from "./app/App";

import "./styles/index.css";

/*
 * Feature-specific CSS remains temporarily available.
 * It will be migrated with its owning feature.
 */
import "./features/instructor/instructor-forms.css";

const rootElementMB = document.getElementById("root");

if (!rootElementMB) {
  throw new Error("Application root element was not found");
}

ReactDOM.createRoot(rootElementMB).render(
  <React.StrictMode>
    <AppMB />
  </React.StrictMode>,
);
