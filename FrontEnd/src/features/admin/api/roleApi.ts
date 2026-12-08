import apiClientMB from "../../../lib/axios";
import type {
  RoleMB,
  RoleCreateRequestMB,
  RoleAssignmentRequestMB,UserRoleAssignmentMB,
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
  const response = await apiClientMB.get<RoleMB>(
    `/roles/${roleId}`,
  );

  return response.data;
}

export async function createRoleMB(
  data: RoleCreateRequestMB,
) {
  const response = await apiClientMB.post<RoleMB>(
    "/roles",
    data,
  );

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
  const response = await apiClientMB.delete(
    `/roles/${roleId}`,
  );

  return response.data;
}

export async function assignRoleToUserMB(
  data: RoleAssignmentRequestMB,
) {
  const response = await apiClientMB.post(
    "/roles/assign",
    data,
  );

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
