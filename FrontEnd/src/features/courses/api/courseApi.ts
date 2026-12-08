
import apiClientMB from "../../../lib/axios";
import type {
  CourseListResponseMB,
  CourseMB,
  CourseSectionMB,
  LessonMB,
} from "../types/courseTypes";

type CourseCatalogParamsMB = {
  page?: number;
  page_size?: number;
  search?: string;
  level?: string;
};

export async function getCoursesMB(
  params: CourseCatalogParamsMB = {},
) {
  const response = await apiClientMB.get<CourseListResponseMB>(
    "/courses/catalog",
    { params },
  );

  return response.data;
}

export async function getCourseDetailsMB(slug: string) {
  const response = await apiClientMB.get<CourseMB>(
    `/courses/public/${encodeURIComponent(slug)}`,
  );

  return response.data;
}

export async function getMyCoursesMB(
  page = 1,
  pageSize = 20,
) {
  const response = await apiClientMB.get<CourseListResponseMB>(
    "/courses/mine",
    {
      params: {
        page,
        page_size: pageSize,
      },
    },
  );

  return response.data;
}

export async function getCourseSectionsMB(courseId: number) {
  const response = await apiClientMB.get<CourseSectionMB[]>(
    `/courses/${courseId}/sections`,
  );

  return response.data;
}

export async function getSectionLessonsMB(sectionId: number) {
  const response = await apiClientMB.get<LessonMB[]>(
    `/sections/${sectionId}/lessons`,
  );

  return response.data;
}

export async function getPublicCourseSectionsMB(courseId: number) {
  const response = await apiClientMB.get<CourseSectionMB[]>(
    `/public/courses/${courseId}/sections`,
  );

  return response.data;
}

export async function getPublicSectionLessonsMB(sectionId: number) {
  const response = await apiClientMB.get<LessonMB[]>(
    `/public/sections/${sectionId}/lessons`,
  );

  return response.data;
}

export async function getLessonPreviewMB(lessonId: number) {
  const response = await apiClientMB.get<LessonMB>(
    `/lessons/${lessonId}/preview`,
  );

  return response.data;
}
