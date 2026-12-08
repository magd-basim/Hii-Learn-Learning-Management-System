import apiClientMB from "../../../lib/axios";
import type { PermissionMB } from "../types/adminTypes";

import type { EffectivePermissionMB } from "../../auth/types/authTypes";
export async function getPermissionsMB(
  activeOnly = false,
) {
  const response = await apiClientMB.get<PermissionMB[]>(
    "/permissions",
    {
      params: { active_only: activeOnly },
    },
  );

  return response.data;
}

export async function assignPermissionToRoleMB(
  roleId: number,
  permissionId: number,
) {
  const response = await apiClientMB.post(
    `/roles/${roleId}/permissions`,
    null,
    {
      params: { permission_id: permissionId },
    },
  );

  return response.data;
}

export async function removePermissionFromRoleMB(
  roleId: number,
  permissionId: number,
) {
  const response = await apiClientMB.delete(
    `/roles/${roleId}/permissions/${permissionId}`,
  );

  return response.data;
}

export async function getUserEffectivePermissionsMB(
  userId: number,
  scopeType: "system" | "course" = "system",
  scopeId?: number,
) {
  const response = await apiClientMB.get<EffectivePermissionMB[]>(
    `/permissions/users/${userId}/effective`,
    {
      params: {
        scope_type: scopeType,
        ...(scopeType === "course" && scopeId
          ? { scope_id: scopeId }
          : {}),
      },
    },
  );

  return response.data;
}
