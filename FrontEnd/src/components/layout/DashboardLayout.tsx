
import { NavLink, Outlet, useNavigate } from "react-router-dom";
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
  const { user, permissions, logoutMB } = useAuthMB();
  const navigate = useNavigate();

  const permissionCodes = permissions.map(
    (item) => item.code,
  );

  async function handleLogoutMB() {
    await logoutMB();
    navigate("/login", { replace: true });
  }

  return (
    <div className="dashboard-layout">
      <aside className="dashboard-sidebar">
        <NavLink to="/" className="brand">
          Hii Learn
        </NavLink>

        <h2>{title}</h2>

        <nav>
          {links
            .filter(
              (link) =>
                !link.permission ||
                permissionCodes.includes(link.permission),
            )
            .map((link) => (
              <NavLink
                key={link.path}
                to={link.path}
                className={({ isActive }) =>
                  isActive ? "nav-link active" : "nav-link"
                }
              >
                {link.label}
              </NavLink>
            ))}
        </nav>
      </aside>

      <div className="dashboard-main">
        <header className="dashboard-header">
          <div>
            {user?.first_name} {user?.last_name}
          </div>

          <button type="button" onClick={handleLogoutMB}>
            Logout
          </button>
        </header>

        <main className="dashboard-content">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
