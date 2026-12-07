
import {
  Navigate,
  Route,
  Routes,
} from "react-router-dom";

function HomePageMB() {
  return (
    <main className="page-container">
      <h1>Hii Learn</h1>
      <p>Learning Management System</p>
      <p>Frontend initialization completed.</p>
    </main>
  );
}

function UnauthorizedPageMB() {
  return (
    <main className="page-container">
      <h1>403 - Unauthorized</h1>
      <p>You do not have permission to access this page.</p>
    </main>
  );
}

function NotFoundPageMB() {
  return (
    <main className="page-container">
      <h1>404 - Page Not Found</h1>
      <p>The requested page does not exist.</p>
    </main>
  );
}

export default function RouterMB() {
  return (
    <Routes>
      <Route
        path="/"
        element={<HomePageMB />}
      />

      <Route
        path="/unauthorized"
        element={<UnauthorizedPageMB />}
      />

      <Route
        path="/404"
        element={<NotFoundPageMB />}
      />

      <Route
        path="*"
        element={<Navigate to="/404" replace />}
      />
    </Routes>
  );
}
