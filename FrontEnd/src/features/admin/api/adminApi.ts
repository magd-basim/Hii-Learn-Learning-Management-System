import apiClientMB from "../../../lib/axios";

import type {
  AdminDashboardStatisticsMB,
  AdminPaginatedResponseMB,
} from "../types/adminTypes";

import type { UserMB } from "../../auth/types/authTypes";
import type {
  CourseMB,
  EnrollmentMB,
} from "../../courses/types/courseTypes";

type AdminListParamsMB = {
  page?: number;
  page_size?: number;
  search?: string;
  status?: string;
};

type AdminUserListParamsMB = AdminListParamsMB & {
  is_active?: boolean;
};

type AdminEnrollmentListParamsMB = AdminListParamsMB & {
  course_id?: number;
  student_id?: number;
};

export async function getAdminDashboardStatisticsMB() {
  const response = await apiClientMB.get<AdminDashboardStatisticsMB>(
    "/admin/dashboard/statistics",
  );

  return response.data;
}

export async function getAdminUsersMB(
  params: AdminUserListParamsMB = {},
) {
  const response = await apiClientMB.get<
    AdminPaginatedResponseMB<UserMB>
  >("/admin/users", { params });

  return response.data;
}

export async function updateAdminUserStatusMB(
  userId: number,
  isActive: boolean,
) {
  const response = await apiClientMB.patch(
    `/admin/users/${userId}/status`,
    { is_active: isActive },
  );

  return response.data;
}

export async function getAdminCoursesMB(
  params: AdminListParamsMB = {},
) {
  const response = await apiClientMB.get<
    AdminPaginatedResponseMB<CourseMB>
  >("/admin/courses", { params });

  return response.data;
}

export async function getAdminEnrollmentsMB(
  params: AdminEnrollmentListParamsMB = {},
) {
  const response = await apiClientMB.get<
    AdminPaginatedResponseMB<EnrollmentMB>
  >("/admin/enrollments", { params });

  return response.data;
}
