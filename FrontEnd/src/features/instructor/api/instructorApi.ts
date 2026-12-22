import apiClientMB from "../../../lib/axios";

import type {
  LessonMaterialMB,
  StoredFileUploadResponseMB,
} from "../../student/types/studentTypes";
import type {
  CourseMB,
  CourseSectionMB,
  LessonMB,
  CourseListResponseMB,
} from "../../courses/types/courseTypes";

import type {
  AnnouncementMB,
  DiscussionReplyMB,
  DiscussionThreadMB,
  PaginatedResponseMB,
} from "../../student/types/studentTypes";

import type {
  CourseCreateRequestMB,
  CourseUpdateRequestMB,
  SectionCreateRequestMB,
  LessonCreateRequestMB,
  AssignmentMB,
  AssignmentCreateRequestMB,
  SubmissionMB,
  GradeMB,
} from "../types/instructorTypes";

type AnnouncementCreateRequestMB = {
  title: string;
  content: string;
};

type AnnouncementUpdateRequestMB = {
  title?: string;
  content?: string;
};

type DiscussionCreateRequestMB = {
  title: string;
  content: string;
  lesson_id?: number | null;
};

type DiscussionUpdateRequestMB = {
  title?: string;
  content?: string;
};

type DiscussionReplyCreateRequestMB = {
  content: string;
  parent_reply_id?: number | null;
};

type DiscussionReplyUpdateRequestMB = {
  content: string;
};

type DiscussionDetailsResponseMB = {
  thread: DiscussionThreadMB;
  replies: PaginatedResponseMB<DiscussionReplyMB>;
};

type PaginatedResponseLocalMB<T> = {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
};

export async function getInstructorCoursesMB() {
  const response = await apiClientMB.get<CourseListResponseMB>(
    "/courses/mine",
  );

  return response.data;
}

export async function createInstructorCourseMB(
  data: CourseCreateRequestMB,
) {
  const response = await apiClientMB.post<CourseMB>(
    "/courses",
    data,
  );

  return response.data;
}

export async function getInstructorCourseMB(courseId: number) {
  const response = await apiClientMB.get<CourseMB>(
    `/courses/${courseId}`,
  );

  return response.data;
}

export async function updateInstructorCourseMB(
  courseId: number,
  data: CourseUpdateRequestMB,
) {
  const response = await apiClientMB.put<CourseMB>(
    `/courses/${courseId}`,
    data,
  );

  return response.data;
}

export async function updateInstructorCourseStatusMB(
  courseId: number,
  status: "draft" | "published" | "archived",
) {
  const response = await apiClientMB.patch<CourseMB>(
    `/courses/${courseId}/status`,
    { status },
  );

  return response.data;
}

export async function publishInstructorCourseMB(courseId: number) {
  const response = await apiClientMB.post(
    `/courses/${courseId}/publish`,
  );

  return response.data;
}

export async function unpublishInstructorCourseMB(courseId: number) {
  const response = await apiClientMB.post(
    `/courses/${courseId}/unpublish`,
  );

  return response.data;
}

export async function archiveInstructorCourseMB(courseId: number) {
  const response = await apiClientMB.post<CourseMB>(
    `/courses/${courseId}/archive`,
  );

  return response.data;
}

export async function assignCourseInstructorMB(
  courseId: number,
  userId: number,
  roleCode: "instructor" | "assistant_instructor" = "instructor",
) {
  const response = await apiClientMB.post(
    `/courses/${courseId}/instructors`,
    {
      user_id: userId,
      role_code: roleCode,
    },
  );

  return response.data;
}

export async function getCourseInstructorsMB(courseId: number) {
  const response = await apiClientMB.get(
    `/courses/${courseId}/instructors`,
  );

  return response.data;
}

export async function createCourseSectionMB(
  courseId: number,
  data: SectionCreateRequestMB,
) {
  const response = await apiClientMB.post<CourseSectionMB>(
    `/courses/${courseId}/sections`,
    data,
  );

  return response.data;
}

export async function updateCourseSectionMB(
  sectionId: number,
  data: Partial<SectionCreateRequestMB> & {
    is_published?: boolean;
  },
) {
  const response = await apiClientMB.put<CourseSectionMB>(
    `/sections/${sectionId}`,
    data,
  );

  return response.data;
}

export async function deleteCourseSectionMB(sectionId: number) {
  const response = await apiClientMB.delete(
    `/sections/${sectionId}`,
  );

  return response.data;
}

export async function reorderCourseSectionsMB(
  courseId: number,
  itemIds: number[],
) {
  const response = await apiClientMB.patch(
    `/courses/${courseId}/sections/reorder`,
    { item_ids: itemIds },
  );

  return response.data;
}

export async function createLessonMB(
  sectionId: number,
  data: LessonCreateRequestMB,
) {
  const response = await apiClientMB.post<LessonMB>(
    `/sections/${sectionId}/lessons`,
    data,
  );

  return response.data;
}

export async function updateLessonMB(
  lessonId: number,
  data: Partial<LessonCreateRequestMB>,
) {
  const response = await apiClientMB.put<LessonMB>(
    `/lessons/${lessonId}`,
    data,
  );

  return response.data;
}

export async function deleteLessonMB(lessonId: number) {
  const response = await apiClientMB.delete(
    `/lessons/${lessonId}`,
  );

  return response.data;
}

export async function publishLessonMB(lessonId: number) {
  const response = await apiClientMB.post<LessonMB>(
    `/lessons/${lessonId}/publish`,
  );

  return response.data;
}

export async function unpublishLessonMB(lessonId: number) {
  const response = await apiClientMB.post<LessonMB>(
    `/lessons/${lessonId}/unpublish`,
  );

  return response.data;
}

export async function reorderLessonsMB(
  sectionId: number,
  itemIds: number[],
) {
  const response = await apiClientMB.patch(
    `/sections/${sectionId}/lessons/reorder`,
    { item_ids: itemIds },
  );

  return response.data;
}

export async function createAssignmentMB(
  courseId: number,
  data: AssignmentCreateRequestMB,
) {
  const response = await apiClientMB.post<AssignmentMB>(
    `/courses/${courseId}/assignments`,
    data,
  );

  return response.data;
}

export async function getCourseAssignmentsMB(
  courseId: number,
  page = 1,
  pageSize = 20,
) {
  const response = await apiClientMB.get<
    PaginatedResponseLocalMB<AssignmentMB>
  >(`/courses/${courseId}/assignments`, {
    params: {
      page,
      page_size: pageSize,
    },
  });

  return response.data;
}

export async function updateAssignmentMB(
  assignmentId: number,
  data: Partial<AssignmentCreateRequestMB>,
) {
  const response = await apiClientMB.put<AssignmentMB>(
    `/assignments/${assignmentId}`,
    data,
  );

  return response.data;
}

export async function publishAssignmentMB(assignmentId: number) {
  const response = await apiClientMB.post<AssignmentMB>(
    `/assignments/${assignmentId}/publish`,
  );

  return response.data;
}

export async function closeAssignmentMB(assignmentId: number) {
  const response = await apiClientMB.post<AssignmentMB>(
    `/assignments/${assignmentId}/close`,
  );

  return response.data;
}

export async function getAssignmentSubmissionsMB(
  assignmentId: number,
  page = 1,
  pageSize = 20,
) {
  const response = await apiClientMB.get<
    PaginatedResponseLocalMB<SubmissionMB>
  >(`/assignments/${assignmentId}/submissions`, {
    params: {
      page,
      page_size: pageSize,
    },
  });

  return response.data;
}

export async function getSubmissionDetailsMB(submissionId: number) {
  const response = await apiClientMB.get<SubmissionMB>(
    `/submissions/${submissionId}`,
  );

  return response.data;
}

export async function gradeSubmissionMB(
  submissionId: number,
  score: number,
  feedback: string,
) {
  const response = await apiClientMB.post<GradeMB>(
    `/submissions/${submissionId}/grade`,
    {
      score,
      feedback: feedback || null,
    },
  );

  return response.data;
}

export async function updateSubmissionGradeMB(
  gradeId: number,
  score: number,
  feedback: string,
) {
  const response = await apiClientMB.put<GradeMB>(
    `/grades/${gradeId}`,
    {
      score,
      feedback: feedback || null,
    },
  );

  return response.data;
}

export async function getCourseGradingOverviewMB(
  courseId: number,
  page = 1,
  pageSize = 20,
) {
  const response = await apiClientMB.get(
    `/courses/${courseId}/grading-overview`,
    {
      params: {
        page,
        page_size: pageSize,
      },
    },
  );

  return response.data;
}

export async function getCourseStudentProgressMB(
  courseId: number,
  page = 1,
  pageSize = 20,
) {
  const response = await apiClientMB.get(
    `/courses/${courseId}/students/progress`,
    {
      params: {
        page,
        page_size: pageSize,
      },
    },
  );

  return response.data;
}

/*
|--------------------------------------------------------------------------
| Course Announcements
|--------------------------------------------------------------------------
*/

export async function createCourseAnnouncementMB(
  courseId: number,
  data: AnnouncementCreateRequestMB,
) {
  const response = await apiClientMB.post<AnnouncementMB>(
    `/courses/${courseId}/announcements`,
    data,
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

export async function updateCourseAnnouncementMB(
  announcementId: number,
  data: AnnouncementUpdateRequestMB,
) {
  const response = await apiClientMB.put<AnnouncementMB>(
    `/announcements/${announcementId}`,
    data,
  );

  return response.data;
}

export async function deleteCourseAnnouncementMB(
  announcementId: number,
) {
  await apiClientMB.delete(
    `/announcements/${announcementId}`,
  );
}

export async function publishCourseAnnouncementMB(
  announcementId: number,
) {
  const response = await apiClientMB.post<AnnouncementMB>(
    `/announcements/${announcementId}/publish`,
  );

  return response.data;
}

/*
|--------------------------------------------------------------------------
| Course Discussions
|--------------------------------------------------------------------------
*/

export async function createCourseDiscussionMB(
  courseId: number,
  data: DiscussionCreateRequestMB,
) {
  const response = await apiClientMB.post<DiscussionThreadMB>(
    `/courses/${courseId}/discussions`,
    data,
  );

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

export async function getCourseDiscussionDetailsMB(
  threadId: number,
  page = 1,
  pageSize = 50,
) {
  const response = await apiClientMB.get<DiscussionDetailsResponseMB>(
    `/discussions/${threadId}`,
    {
      params: {
        page,
        page_size: pageSize,
      },
    },
  );

  return response.data;
}

export async function updateCourseDiscussionMB(
  threadId: number,
  data: DiscussionUpdateRequestMB,
) {
  const response = await apiClientMB.put<DiscussionThreadMB>(
    `/discussions/${threadId}`,
    data,
  );

  return response.data;
}

export async function closeCourseDiscussionMB(
  threadId: number,
) {
  const response = await apiClientMB.post<DiscussionThreadMB>(
    `/discussions/${threadId}/close`,
  );

  return response.data;
}

export async function deleteCourseDiscussionMB(
  threadId: number,
) {
  await apiClientMB.delete(
    `/discussions/${threadId}`,
  );
}

export async function createCourseDiscussionReplyMB(
  threadId: number,
  data: DiscussionReplyCreateRequestMB,
) {
  const response = await apiClientMB.post<DiscussionReplyMB>(
    `/discussions/${threadId}/replies`,
    data,
  );

  return response.data;
}

export async function updateCourseDiscussionReplyMB(
  replyId: number,
  data: DiscussionReplyUpdateRequestMB,
) {
  const response = await apiClientMB.put<DiscussionReplyMB>(
    `/discussion-replies/${replyId}`,
    data,
  );

  return response.data;
}

export async function deleteCourseDiscussionReplyMB(
  replyId: number,
) {
  await apiClientMB.delete(
    `/discussion-replies/${replyId}`,
  );
}

export async function getAssignmentDetailsMB(
  assignmentId: number,
) {
  const response = await apiClientMB.get<AssignmentMB>(
    `/assignments/${assignmentId}`,
  );

  return response.data;
}

export async function getSubmissionGradeMB(
  submissionId: number,
) {
  const response = await apiClientMB.get<GradeMB>(
    `/submissions/${submissionId}/grade`,
  );

  return response.data;
}

export async function uploadLearningFileMB(
  file: File,
) {
  const formDataMB = new FormData();

  formDataMB.append("uploaded_file", file);

  const response =
    await apiClientMB.post<StoredFileUploadResponseMB>(
      "/files/upload",
      formDataMB,
    );

  return response.data;
}

export async function getFileInformationMB(
  fileId: number,
) {
  const response =
    await apiClientMB.get<StoredFileUploadResponseMB>(
      `/files/${fileId}`,
    );

  return response.data;
}

export async function downloadSubmissionFileMB(
  submissionId: number,
  fileId: number,
) {
  const response = await apiClientMB.get<Blob>(
    `/submissions/${submissionId}/files/${fileId}/download`,
    {
      responseType: "blob",
    },
  );

  return response.data;
}

export async function createLessonMaterialMB(
  lessonId: number,
  data: {
    title: string;
    file_url: string;
    file_type: string;
    file_size: number;
  },
) {
  const response = await apiClientMB.post<LessonMaterialMB>(
    `/lessons/${lessonId}/materials`,
    data,
  );

  return response.data;
}

export async function getLessonMaterialsMB(
  lessonId: number,
) {
  const response = await apiClientMB.get<LessonMaterialMB[]>(
    `/lessons/${lessonId}/materials`,
  );

  return response.data;
}

export async function deleteLessonMaterialMB(
  materialId: number,
) {
  await apiClientMB.delete(
    `/lesson-materials/${materialId}`,
  );
}

export async function getCourseStudentsMB(
  courseId: number,
  page = 1,
  pageSize = 20,
  status?: "pending" | "active" | "completed" | "cancelled",
) {
  const response = await apiClientMB.get<{
    items: {
      enrollment_id: number;
      student_id: number;
      username: string;
      email: string;
      first_name: string;
      last_name: string;
      status: string;
      enrolled_at: string;
      activated_at: string | null;
    }[];
    total: number;
    page: number;
    page_size: number;
    pages: number;
  }>(`/courses/${courseId}/students`, {
    params: {
      page,
      page_size: pageSize,
      ...(status ? { status } : {}),
    },
  });

  return response.data;
}