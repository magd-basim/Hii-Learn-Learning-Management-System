
import type { ReactNode } from "react";
import { AuthProviderMB } from "../features/auth/context/AuthContext";

type AppProvidersPropsMB = {
  children: ReactNode;
};

export function AppProvidersMB({
  children,
}: AppProvidersPropsMB) {
  return (
    <AuthProviderMB>
      {children}
    </AuthProviderMB>
  );
}
