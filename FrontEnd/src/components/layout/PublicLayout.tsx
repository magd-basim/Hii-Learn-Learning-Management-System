
import { Link, Outlet } from "react-router-dom";

export default function PublicLayoutMB() {
  return (
    <div className="public-layout">
      <header className="public-header">
        <Link to="/" className="brand">
          Hii Learn
        </Link>

        <nav>
          <Link to="/courses">Courses</Link>
          <Link to="/login">Login</Link>
          <Link to="/register">Register</Link>
        </nav>
      </header>

      <main className="public-content">
        <Outlet />
      </main>
    </div>
  );
}
