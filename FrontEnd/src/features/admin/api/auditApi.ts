import apiClientMB from "../../../lib/axios";
import type { AuditLogMB } from "../types/adminTypes";

type AuditLogParamsMB = {
  limit?: number;
  offset?: number;
  action?: string;
  resource_type?: string;
  user_id?: number;
};

export async function getAuditLogsMB(
  params: AuditLogParamsMB = {},
) {
  const response = await apiClientMB.get<AuditLogMB[]>(
    "/admin/audit-logs",
    { params },
  );

  return response.data;
}

export async function getUserAuditLogsMB(
  userId: number,
  limit = 100,
  offset = 0,
) {
  const response = await apiClientMB.get<AuditLogMB[]>(
    `/admin/audit-logs/users/${userId}`,
    {
      params: { limit, offset },
    },
  );

  return response.data;
}
