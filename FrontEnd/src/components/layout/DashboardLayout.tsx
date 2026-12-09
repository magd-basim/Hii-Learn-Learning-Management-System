import {
  useEffect,
  useId,
  useState,
} from "react";

import {
  NavLink,
  Outlet,
  useLocation,
  useNavigate,
} from "react-router-dom";

import { useAuthMB } from "../../features/auth/context/AuthContext";

type DashboardLayoutPropsMB = {
  title: string;
  links: Array<{
    label: string;
    path: string;
    permission?: string;
  }>;
};

export default function DashboardLayoutMB({
  title,
  links,
}: DashboardLayoutPropsMB) {
  const {
    user,
    permissions,
    logoutMB,
  } = useAuthMB();

  const navigate = useNavigate();
  const location = useLocation();

  const sidebarId = useId();

  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [isLoggingOut, setIsLoggingOut] = useState(false);

  const permissionCodes = permissions.map(
    (item) => item.code
  );

  useEffect(() => {
    setIsSidebarOpen(false);
  }, [location.pathname]);

  useEffect(() => {
    if (!isSidebarOpen) {
      return;
    }

    const previousOverflow = document.body.style.overflow;

    document.body.style.overflow = "hidden";

    function handleEscapeMB(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setIsSidebarOpen(false);
      }
    }

    document.addEventListener(
      "keydown",
      handleEscapeMB
    );

    return () => {
      document.body.style.overflow = previousOverflow;

      document.removeEventListener(
        "keydown",
        handleEscapeMB
      );
    };
  }, [isSidebarOpen]);

  function closeSidebarMB() {
    setIsSidebarOpen(false);
  }

  async function handleLogoutMB() {
    if (isLoggingOut) {
      return;
    }

    setIsLoggingOut(true);

    try {
      await logoutMB();

      navigate("/login", {
        replace: true,
      });
    } finally {
      setIsLoggingOut(false);
    }
  }

  return (
    <div className="dashboard-layout">
      <a
        href="#main-content"
        className="skip-link"
      >
        Skip to content
      </a>

      {isSidebarOpen && (
        <button
          type="button"
          className="dashboard-sidebar-backdrop"
          aria-label="Close navigation"
          onClick={closeSidebarMB}
        />
      )}

      <aside
        id={sidebarId}
        className="dashboard-sidebar"
        data-mobile-open={isSidebarOpen}
        aria-label={`${title} navigation`}
      >
        <div className="dashboard-sidebar-heading">
          <NavLink
            to="/"
            className="brand"
            onClick={closeSidebarMB}
          >
            Hii Learn
          </NavLink>

          <button
            type="button"
            className="dashboard-sidebar-close"
            onClick={closeSidebarMB}
            aria-label="Close navigation"
          >
            Close
          </button>
        </div>

        <h2>{title}</h2>

        <nav aria-label={`${title} menu`}>
          {links
            .filter(
              (link) =>
                !link.permission ||
                permissionCodes.includes(link.permission)
            )
            .map((link) => (
              <NavLink
                key={link.path}
                to={link.path}
                end={
                  link.path === "/admin" ||
                  link.path === "/instructor" ||
                  link.path === "/student"
                }
                onClick={closeSidebarMB}
                className={({ isActive }) =>
                  isActive
                    ? "nav-link active"
                    : "nav-link"
                }
              >
                {link.label}
              </NavLink>
            ))}
        </nav>
      </aside>

      <div className="dashboard-main">
        <header className="dashboard-header">
          <button
            type="button"
            className="dashboard-menu-toggle"
            aria-label="Open navigation"
            aria-controls={sidebarId}
            aria-expanded={isSidebarOpen}
            onClick={() => {
              setIsSidebarOpen((current) => !current);
            }}
          >
            Menu
          </button>

          <div
            className="dashboard-user"
            aria-label="Current user"
          >
            {[
              user?.first_name,
              user?.last_name,
            ]
              .filter(Boolean)
              .join(" ") || "Account"}
          </div>

          <button
            type="button"
            onClick={handleLogoutMB}
            disabled={isLoggingOut}
            aria-busy={isLoggingOut}
          >
            {isLoggingOut ? "Logging out..." : "Logout"}
          </button>
        </header>

        <main
          id="main-content"
          className="dashboard-content"
          tabIndex={-1}
        >
          <Outlet />
        </main>
      </div>
    </div>
  );
}