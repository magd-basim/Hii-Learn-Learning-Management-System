import type { SessionMB} from "../../auth/types/authTypes";
import apiClientMB from "../../../lib/axios";

import type {
  AdminDashboardStatisticsMB,
  AdminPaginatedResponseMB,
  CourseInstructorMB,
} from "../types/adminTypes";

import type { UserMB } from "../../auth/types/authTypes";
import type {CourseMB,EnrollmentMB} from "../../courses/types/courseTypes";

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

export async function getAdminCourseInstructorsMB(
  courseId: number,
) {
  const response = await apiClientMB.get<CourseInstructorMB[]>(
    `/admin/courses/${courseId}/instructors`,
  );

  return response.data;
}
export async function getAdminUserDetailsMB(userId: number) {
  const response = await apiClientMB.get<UserMB>(
    `/users/${userId}`,
  );

  return response.data;
}

export async function getAdminUserSessionsMB(userId: number) {
  const response = await apiClientMB.get<SessionMB[]>(
    `/admin/users/${userId}/sessions`,
  );

  return response.data;
}
export async function assignAdminCourseInstructorMB(
  courseId: number,
  userId: number,
  roleCode: "instructor" | "assistant_instructor",
) {
  const response = await apiClientMB.post(
    `/admin/courses/${courseId}/instructors`,
    {
      user_id: userId,
      role_code: roleCode,
    },
  );

  return response.data;
}

export async function removeAdminCourseInstructorMB(
  courseId: number,
  userId: number,
  roleCode: "instructor" | "assistant_instructor",
) {
  const response = await apiClientMB.delete(
    `/admin/courses/${courseId}/instructors/${userId}`,
    {
      params: {
        role_code: roleCode,
      },
    },
  );

  return response.data;
}

export async function publishAdminCourseMB(courseId: number) {
  const response = await apiClientMB.post<CourseMB>(
    `/admin/courses/${courseId}/publish`,
  );

  return response.data;
}

export async function unpublishAdminCourseMB(courseId: number) {
  const response = await apiClientMB.post<CourseMB>(
    `/admin/courses/${courseId}/unpublish`,
  );

  return response.data;
}

export async function archiveAdminCourseMB(courseId: number) {
  const response = await apiClientMB.post<CourseMB>(
    `/admin/courses/${courseId}/archive`,
  );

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

export async function updateAdminEnrollmentStatusMB(
  enrollmentId: number,
  status: "active" | "cancelled",
) {
  const response = await apiClientMB.patch<EnrollmentMB>(
    `/admin/enrollments/${enrollmentId}/status`,
    { status },
  );

  return response.data;
}
