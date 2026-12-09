
import React from "react";
import ReactDOM from "react-dom/client";

import AppMB from "./app/App";

import "./styles/global.css";
import "./styles/foundation.css";
import "./styles/components.css";
import "./styles/forms.css";
import "./styles/courses.css";

import "./features/instructor/instructor-forms.css";

const rootElement = document.getElementById("root");

if (!rootElement) {
  throw new Error("Application root element was not found");
}

ReactDOM.createRoot(rootElement).render(
  <React.StrictMode>
    <AppMB />
  </React.StrictMode>,
);
