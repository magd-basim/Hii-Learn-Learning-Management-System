import apiClientMB from "../../../lib/axios";

import type {
  AnnouncementMB,
  AssignmentMB,
  CertificateMB,
  CertificateVerificationMB,
  DiscussionReplyMB,
  DiscussionThreadMB,
  GradeMB,
  LessonProgressMB,
  LessonMaterialMB,
  NotificationCountMB,
  NotificationMB,
  PaginatedResponseMB,
  StudentEnrollmentMB,
  StudentGradeSummaryMB,
  StudentLearningOverviewMB,
  SubmissionCreateRequestMB,
  SubmissionMB,
  StoredFileUploadResponseMB,
} from "../types/studentTypes";

import type {
  CourseMB,
  CourseSectionMB,
  LessonMB,
} from "../../courses/types/courseTypes";

export async function getMyEnrollmentsMB(
  page = 1,
  pageSize = 100,
  status?: "pending" | "active" | "completed" | "cancelled",
) {
  const response = await apiClientMB.get<
    PaginatedResponseMB<StudentEnrollmentMB>
  >("/enrollments/me", {
    params: {
      page,
      page_size: pageSize,
      status,
    },
  });

  return response.data;
}

export async function getEnrolledCourseDetailsMB(
  courseId: number,
) {
  const response = await apiClientMB.get<CourseMB>(
    `/courses/${courseId}`,
  );

  return response.data;
}

export async function getStudentLearningOverviewMB() {
  const response = await apiClientMB.get<
    StudentLearningOverviewMB[]
  >("/users/me/learning-overview");

  return response.data;
}

export async function getStudentCourseProgressMB(
  courseId: number,
) {
  const response = await apiClientMB.get<StudentLearningOverviewMB>(
    `/courses/${courseId}/progress/me`,
  );

  return response.data;
}

export async function getStudentCourseSectionsMB(
  courseId: number,
) {
  const response = await apiClientMB.get<CourseSectionMB[]>(
    `/courses/${courseId}/sections`,
  );

  return response.data;
}

export async function getStudentSectionLessonsMB(
  sectionId: number,
) {
  const response = await apiClientMB.get<LessonMB[]>(
    `/sections/${sectionId}/lessons`,
  );

  return response.data;
}

export async function getStudentLessonDetailsMB(
  lessonId: number,
) {
  const response = await apiClientMB.get<LessonMB>(
    `/lessons/${lessonId}`,
  );

  return response.data;
}

export async function getStudentLessonMaterialsMB(
  lessonId: number,
) {
  const response = await apiClientMB.get<LessonMaterialMB[]>(
    `/lessons/${lessonId}/materials`,
  );

  return response.data;
}

export async function recordLessonAccessMB(
  lessonId: number,
) {
  const response = await apiClientMB.post<LessonProgressMB>(
    `/lessons/${lessonId}/access`,
  );

  return response.data;
}

export async function completeLessonMB(
  lessonId: number,
) {
  const response = await apiClientMB.post<LessonProgressMB>(
    `/lessons/${lessonId}/complete`,
  );

  return response.data;
}

export async function markLessonIncompleteMB(
  lessonId: number,
) {
  const response = await apiClientMB.post<LessonProgressMB>(
    `/lessons/${lessonId}/incomplete`,
  );

  return response.data;
}

export async function getStudentAssignmentsForCourseMB(
  courseId: number,
  page = 1,
  pageSize = 100,
) {
  const response = await apiClientMB.get<
    PaginatedResponseMB<AssignmentMB>
  >(`/courses/${courseId}/assignments`, {
    params: {
      page,
      page_size: pageSize,
    },
  });

  return response.data;
}

export async function getStudentAssignmentDetailsMB(
  assignmentId: number,
) {
  const response = await apiClientMB.get<AssignmentMB>(
    `/assignments/${assignmentId}`,
  );

  return response.data;
}

export async function getMyAssignmentSubmissionsMB(
  assignmentId: number,
  page = 1,
  pageSize = 100,
) {
  const response = await apiClientMB.get<
    PaginatedResponseMB<SubmissionMB>
  >(`/assignments/${assignmentId}/submissions/me`, {
    params: {
      page,
      page_size: pageSize,
    },
  });

  return response.data;
}

export async function submitAssignmentMB(
  assignmentId: number,
  data: SubmissionCreateRequestMB,
) {
  const response = await apiClientMB.post<SubmissionMB>(
    `/assignments/${assignmentId}/submissions`,
    data,
  );

  return response.data;
}

export async function updateMySubmissionMB(
  submissionId: number,
  data: {
    text_answer?: string | null;
    file_ids?: number[];
  },
) {
  const response = await apiClientMB.put<SubmissionMB>(
    `/submissions/${submissionId}`,
    data,
  );

  return response.data;
}

export async function getMySubmissionDetailsMB(
  submissionId: number,
) {
  const response = await apiClientMB.get<SubmissionMB>(
    `/submissions/${submissionId}`,
  );

  return response.data;
}

export async function getMySubmissionAttemptsMB(
  submissionId: number,
) {
  const response = await apiClientMB.get<
    PaginatedResponseMB<SubmissionMB>
  >(`/submissions/${submissionId}/attempts`);

  return response.data;
}

export async function getMyCourseGradesMB(
  courseId: number,
) {
  const response = await apiClientMB.get<StudentGradeSummaryMB>(
    `/courses/${courseId}/grades/me`,
  );

  return response.data;
}

export async function getMySubmissionGradeMB(
  submissionId: number,
) {
  const response = await apiClientMB.get<GradeMB>(
    `/submissions/${submissionId}/grade`,
  );

  return response.data;
}

export async function getMyCertificatesMB() {
  const response = await apiClientMB.get<CertificateMB[]>(
    "/certificates/me",
  );

  return response.data;
}

export async function getCertificateDetailsMB(
  certificateId: number,
) {
  const response = await apiClientMB.get<CertificateMB>(
    `/certificates/${certificateId}`,
  );

  return response.data;
}

export async function verifyCertificateMB(
  verificationCode: string,
) {
  const response =
    await apiClientMB.get<CertificateVerificationMB>(
      `/certificates/verify/${encodeURIComponent(
        verificationCode,
      )}`,
    );

  return response.data;
}

export async function getMyNotificationsMB(
  page = 1,
  pageSize = 20,
  unreadOnly = false,
) {
  const response = await apiClientMB.get<
    PaginatedResponseMB<NotificationMB>
  >("/notifications", {
    params: {
      page,
      page_size: pageSize,
      unread_only: unreadOnly,
    },
  });

  return response.data;
}

export async function getUnreadNotificationCountMB() {
  const response = await apiClientMB.get<NotificationCountMB>(
    "/notifications/unread-count",
  );

  return response.data;
}

export async function markNotificationAsReadMB(
  notificationId: number,
) {
  const response = await apiClientMB.post<NotificationMB>(
    `/notifications/${notificationId}/read`,
  );

  return response.data;
}

export async function markAllNotificationsAsReadMB() {
  const response = await apiClientMB.post(
    "/notifications/read-all",
  );

  return response.data;
}

export async function deleteNotificationMB(
  notificationId: number,
) {
  await apiClientMB.delete(
    `/notifications/${notificationId}`,
  );
}

export async function uploadSubmissionFileMB(
  file: File,
) {
  const formData = new FormData();
  formData.append("uploaded_file", file);

  const response =
    await apiClientMB.post<StoredFileUploadResponseMB>(
      "/files/upload",
      formData,
    );

  return response.data;
}

export async function getCourseAnnouncementsMB(
  courseId: number,
  page = 1,
  pageSize = 20,
) {
  const response = await apiClientMB.get<
    PaginatedResponseMB<AnnouncementMB>
  >(`/courses/${courseId}/announcements`, {
    params: {
      page,
      page_size: pageSize,
    },
  });

  return response.data;
}

export async function getCourseDiscussionsMB(
  courseId: number,
  page = 1,
  pageSize = 20,
) {
  const response = await apiClientMB.get<
    PaginatedResponseMB<DiscussionThreadMB>
  >(`/courses/${courseId}/discussions`, {
    params: {
      page,
      page_size: pageSize,
    },
  });

  return response.data;
}

export async function createDiscussionThreadMB(
  courseId: number,
  data: {
    lesson_id?: number | null;
    title: string;
    content: string;
  },
) {
  const response = await apiClientMB.post<DiscussionThreadMB>(
    `/courses/${courseId}/discussions`,
    data,
  );

  return response.data;
}

export async function getDiscussionThreadDetailsMB(
  threadId: number,
  page = 1,
  pageSize = 50,
) {
  const response = await apiClientMB.get<{
    thread: DiscussionThreadMB;
    replies: PaginatedResponseMB<DiscussionReplyMB>;
  }>(`/discussions/${threadId}`, {
    params: {
      page,
      page_size: pageSize,
    },
  });

  return response.data;
}

export async function createDiscussionReplyMB(
  threadId: number,
  data: {
    content: string;
    parent_reply_id?: number | null;
  },
) {
  const response = await apiClientMB.post<DiscussionReplyMB>(
    `/discussions/${threadId}/replies`,
    data,
  );

  return response.data;
}

export async function updateDiscussionReplyMB(
  replyId: number,
  content: string,
) {
  const response = await apiClientMB.put<DiscussionReplyMB>(
    `/discussion-replies/${replyId}`,
    { content },
  );

  return response.data;
}