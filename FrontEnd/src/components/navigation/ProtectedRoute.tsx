
import type { ReactNode } from "react";
import { Navigate, useLocation } from "react-router-dom";
import { useAuthMB } from "../../features/auth/context/AuthContext";

type ProtectedRoutePropsMB = {
  children: ReactNode;
};

export function ProtectedRouteMB({
  children,
}: ProtectedRoutePropsMB) {
  const {
    isAuthenticated,
    isInitializing,
  } = useAuthMB();

  const location = useLocation();

  if (isInitializing) {
    return (
      <div className="page-loading">
        Checking your session...
      </div>
    );
  }

  if (!isAuthenticated) {
    return (
      <Navigate
        to="/login"
        replace
        state={{ from: location }}
      />
    );
  }

  return <>{children}</>;
}
