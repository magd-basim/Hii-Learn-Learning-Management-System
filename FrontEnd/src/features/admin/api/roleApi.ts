import apiClientMB from "../../../lib/axios";

import type {
  RoleMB,
  RoleCreateRequestMB,
  RoleAssignmentRequestMB,
  UserRoleAssignmentMB,
} from "../types/adminTypes";

export async function getRolesMB(
  scopeType?: "system" | "course",
  activeOnly = false,
) {
  const response = await apiClientMB.get<RoleMB[]>("/roles", {
    params: {
      ...(scopeType ? { scope_type: scopeType } : {}),
      active_only: activeOnly,
    },
  });

  return response.data;
}

export async function getRoleDetailsMB(roleId: number) {
  const response = await apiClientMB.get<RoleMB>(`/roles/${roleId}`);

  return response.data;
}

export async function createRoleMB(data: RoleCreateRequestMB) {
  const response = await apiClientMB.post<RoleMB>("/roles", data);

  return response.data;
}

export async function getUserRoleAssignmentsMB(
  userId: number,
  activeOnly = false,
) {
  const response = await apiClientMB.get<UserRoleAssignmentMB[]>(
    `/roles/users/${userId}/assignments`,
    {
      params: {
        active_only: activeOnly,
      },
    },
  );

  return response.data;
}

export async function updateRoleMB(
  roleId: number,
  data: {
    name?: string;
    description?: string | null;
    is_active?: boolean;
  },
) {
  const response = await apiClientMB.put<RoleMB>(
    `/roles/${roleId}`,
    data,
  );

  return response.data;
}

export async function deleteRoleMB(roleId: number) {
  const response = await apiClientMB.delete(`/roles/${roleId}`);

  return response.data;
}

export async function assignRoleToUserMB(
  data: RoleAssignmentRequestMB,
) {
  const response = await apiClientMB.post("/roles/assign", data);

  return response.data;
}

export async function removeRoleAssignmentMB(
  assignmentId: number,
  userId: number,
) {
  const response = await apiClientMB.delete(
    `/roles/assignments/${assignmentId}`,
    {
      params: { user_id: userId },
    },
  );

  return response.data;
}

/**
 * Checks whether the supplied user currently holds the built-in
 * super_admin role in the system scope.
 *
 * This is a UI capability check only. The backend remains responsible
 * for authorizing every protected operation.
 */
export async function isUserSuperAdminMB(
  userId: number,
): Promise<boolean> {
  if (!Number.isInteger(userId) || userId <= 0) {
    return false;
  }

  const [systemRolesMB, assignmentsMB] = await Promise.all([
    getRolesMB("system", true),
    getUserRoleAssignmentsMB(userId, false),
  ]);

  const superAdminRoleMB = systemRolesMB.find(
    (role) =>
      role.code === "super_admin" &&
      role.scope_type === "system" &&
      role.is_active,
  );

  if (!superAdminRoleMB) {
    return false;
  }

  const nowMB = Date.now();

  return assignmentsMB.some((assignment) => {
    if (
      assignment.role_id !== superAdminRoleMB.id ||
      assignment.scope_type !== "system" ||
      assignment.scope_id !== null ||
      !assignment.is_active
    ) {
      return false;
    }

    const startsAtMB = assignment.starts_at
      ? new Date(assignment.starts_at).getTime()
      : null;

    const expiresAtMB = assignment.expires_at
      ? new Date(assignment.expires_at).getTime()
      : null;

    if (startsAtMB !== null && startsAtMB > nowMB) {
      return false;
    }

    if (expiresAtMB !== null && expiresAtMB <= nowMB) {
      return false;
    }

    return true;
  });
}