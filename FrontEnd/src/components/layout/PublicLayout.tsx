import {
  useEffect,
  useId,
  useState,
} from "react";

import {
  Link,
  Outlet,
  useLocation,
} from "react-router-dom";

export default function PublicLayoutMB() {
  const navigationId = useId();
  const location = useLocation();

  const [isNavigationOpen, setIsNavigationOpen] =
    useState(false);

  useEffect(() => {
    setIsNavigationOpen(false);
  }, [location.pathname]);

  function closeNavigationMB() {
    setIsNavigationOpen(false);
  }

  return (
    <div className="public-layout">
      <a
        href="#main-content"
        className="skip-link"
      >
        Skip to content
      </a>

      <header className="public-header">
        <Link
          to="/"
          className="brand"
          onClick={closeNavigationMB}
        >
          Hii Learn
        </Link>

        <button
          type="button"
          className="public-nav-toggle"
          aria-label="Toggle public navigation"
          aria-controls={navigationId}
          aria-expanded={isNavigationOpen}
          onClick={() => {
            setIsNavigationOpen((current) => !current);
          }}
        >
          Menu
        </button>

        <nav
          id={navigationId}
          data-mobile-open={isNavigationOpen}
          aria-label="Main navigation"
          onClick={closeNavigationMB}
        >
          <Link to="/courses">
            Courses
          </Link>

          <Link to="/login">
            Login
          </Link>

          <Link to="/register">
            Register
          </Link>
        </nav>
      </header>

      <main
        id="main-content"
        className="public-content"
        tabIndex={-1}
      >
        <Outlet />
      </main>
    </div>
  );
}