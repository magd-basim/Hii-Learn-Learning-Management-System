
import type { ReactNode } from "react";
import { Navigate } from "react-router-dom";
import { useAuthMB } from "../../features/auth/context/AuthContext";

type PermissionGuardPropsMB = {
  permission?: string;
  anyPermissions?: string[];
  allPermissions?: string[];
  children: ReactNode;
  fallback?: ReactNode;
};

export function hasPermissionMB(
  permissions: string[],
  requiredPermission: string,
): boolean {
  return permissions.includes(requiredPermission);
}

export function hasAnyPermissionMB(
  permissions: string[],
  requiredPermissions: string[],
): boolean {
  return requiredPermissions.some(
    (permission) => permissions.includes(permission),
  );
}

export function hasAllPermissionsMB(
  permissions: string[],
  requiredPermissions: string[],
): boolean {
  return requiredPermissions.every(
    (permission) => permissions.includes(permission),
  );
}

export function PermissionGuardMB({
  permission,
  anyPermissions,
  allPermissions,
  children,
  fallback,
}: PermissionGuardPropsMB) {
  const { permissions } = useAuthMB();

  const permissionCodes = permissions.map(
    (item) => item.code,
  );

  let isAllowed = true;

  if (permission) {
    isAllowed = hasPermissionMB(
      permissionCodes,
      permission,
    );
  }

  if (anyPermissions?.length) {
    isAllowed = isAllowed && hasAnyPermissionMB(
      permissionCodes,
      anyPermissions,
    );
  }

  if (allPermissions?.length) {
    isAllowed = isAllowed && hasAllPermissionsMB(
      permissionCodes,
      allPermissions,
    );
  }

  if (!isAllowed) {
    return fallback ?? <Navigate to="/unauthorized" replace />;
  }

  return <>{children}</>;
}
