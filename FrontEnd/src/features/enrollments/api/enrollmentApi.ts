import apiClientMB from "../../../lib/axios";
import type {
  EnrollmentMB,
} from "../../courses/types/courseTypes";

type EnrollmentListResponseMB = {
  items: EnrollmentMB[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
};

export async function enrollInCourseMB(courseId: number) {
  const response = await apiClientMB.post<EnrollmentMB>(
    `/courses/${courseId}/enroll`,
  );

  return response.data;
}

export async function getMyEnrollmentsMB(
  page = 1,
  pageSize = 20,
  status?: string,
) {
  const response = await apiClientMB.get<EnrollmentListResponseMB>(
    "/enrollments/me",
    {
      params: {
        page,
        page_size: pageSize,
        ...(status ? { status } : {}),
      },
    },
  );

  return response.data;
}

export async function getMyCourseEnrollmentMB(courseId: number) {
  const response = await apiClientMB.get<EnrollmentMB>(
    `/enrollments/me/${courseId}`,
  );

  return response.data;
}

export async function cancelEnrollmentMB(enrollmentId: number) {
  const response = await apiClientMB.post<EnrollmentMB>(
    `/enrollments/${enrollmentId}/cancel`,
  );

  return response.data;
}
