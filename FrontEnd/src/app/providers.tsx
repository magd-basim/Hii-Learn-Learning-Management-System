import type { ReactNode } from "react";
import { AuthProviderMB } from "../features/auth/context/AuthContext";
import { ToastProviderMB } from "../components/feedback/ToastContainer";

type AppProvidersPropsMB = {
  children: ReactNode;
};

export function AppProvidersMB({
  children,
}: AppProvidersPropsMB) {
  return (
    <AuthProviderMB>
      <ToastProviderMB>
        {children}
      </ToastProviderMB>
    </AuthProviderMB>
  );
}
