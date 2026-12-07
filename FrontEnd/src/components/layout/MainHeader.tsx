
import { Link, useNavigate } from "react-router-dom";
import { useAuthMB } from "../../features/auth/context/AuthContext";

export default function MainHeaderMB() {
  const { user, isAuthenticated, logoutMB } = useAuthMB();
  const navigate = useNavigate();

  async function handleLogoutMB() {
    await logoutMB();
    navigate("/login", { replace: true });
  }

  return (
    <header className="public-header">
      <Link to="/" className="brand">
        Hii Learn
      </Link>

      <nav>
        <Link to="/courses">Courses</Link>

        {isAuthenticated ? (
          <>
            <Link to="/profile">
              {user?.first_name ?? "My account"}
            </Link>
            <button type="button" onClick={handleLogoutMB}>
              Logout
            </button>
          </>
        ) : (
          <>
            <Link to="/login">Login</Link>
            <Link to="/register">Register</Link>
          </>
        )}
      </nav>
    </header>
  );
}
