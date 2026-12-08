import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";

import apiClientMB, {
  handleApiErrorMB,
} from "../../../lib/axios";

import {
  getEnrolledCourseDetailsMB,
  getStudentCourseProgressMB,
  getStudentCourseSectionsMB,
  getStudentSectionLessonsMB,
  getStudentLessonDetailsMB,
  recordLessonAccessMB,
} from "../api/studentApi";

import type {
  CourseMB,
  CourseSectionMB,
  LessonMB,
} from "../../courses/types/courseTypes";

import type {
  StudentLearningOverviewMB,
} from "../types/studentTypes";

import CourseLearningLayoutMB from "../components/CourseLearningLayout";
import LessonViewerMB from "../components/LessonViewer";
import LessonNavigationMB from "../components/LessonNavigation";
import LessonMaterialListMB, {
  type LessonMaterialMB,
} from "../components/LessonMaterialList";
import LessonCompletionButtonMB from "../components/LessonCompletionButton";

export default function LessonPageMB() {
  const { courseId, lessonId } = useParams();

  const [course, setCourse] = useState<CourseMB | null>(null);
  const [sections, setSections] = useState<CourseSectionMB[]>([]);
  const [lessons, setLessons] = useState<LessonMB[]>([]);
  const [lesson, setLesson] = useState<LessonMB | null>(null);
  const [materials, setMaterials] = useState<LessonMaterialMB[]>([]);
  const [progress, setProgress] =
    useState<StudentLearningOverviewMB | null>(null);

  const [completed, setCompleted] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadLessonPageMB() {
      const courseNumber = Number(courseId);
      const lessonNumber = Number(lessonId);

      if (
        !courseId ||
        !lessonId ||
        !Number.isInteger(courseNumber) ||
        !Number.isInteger(lessonNumber)
      ) {
        setError("Invalid course or lesson identifier.");
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        setError("");

        const [
          courseResponse,
          sectionsResponse,
          progressResponse,
          lessonResponse,
        ] = await Promise.all([
          getEnrolledCourseDetailsMB(courseNumber),
          getStudentCourseSectionsMB(courseNumber),
          getStudentCourseProgressMB(courseNumber),
          getStudentLessonDetailsMB(lessonNumber),
        ]);

        const lessonResponses = await Promise.all(
          sectionsResponse.map((section) =>
            getStudentSectionLessonsMB(section.id),
          ),
        );

        const allLessons = lessonResponses.flat();

        if (
          lessonResponse.section_id &&
          !sectionsResponse.some(
            (section) => section.id === lessonResponse.section_id,
          )
        ) {
          throw new Error("This lesson does not belong to this course.");
        }

        const materialResponse =
          await apiClientMB.get<LessonMaterialMB[]>(
            `/lessons/${lessonNumber}/materials`,
          );

        await recordLessonAccessMB(lessonNumber);

        setCourse(courseResponse);
        setSections(sectionsResponse);
        setLessons(allLessons);
        setLesson(lessonResponse);
        setMaterials(materialResponse.data);
        setProgress(progressResponse);

        setCompleted(
          progressResponse.lesson_progress.some(
            (item) =>
              item.lesson_id === lessonNumber &&
              item.is_completed,
          ),
        );
      } catch (requestError) {
        setError(handleApiErrorMB(requestError));
      } finally {
        setLoading(false);
      }
    }

    loadLessonPageMB();
  }, [courseId, lessonId]);

  const orderedLessons = useMemo(
    () =>
      [...lessons].sort((first, second) => {
        const firstSectionPosition =
          sections.find(
            (section) => section.id === first.section_id,
          )?.position ?? 0;

        const secondSectionPosition =
          sections.find(
            (section) => section.id === second.section_id,
          )?.position ?? 0;

        if (firstSectionPosition !== secondSectionPosition) {
          return firstSectionPosition - secondSectionPosition;
        }

        return first.position - second.position;
      }),
    [lessons, sections],
  );

  if (loading) {
    return <div className="page-loading">Loading lesson...</div>;
  }

  if (error) {
    return <div className="error-state">{error}</div>;
  }

  if (!course || !lesson) {
    return <div className="empty-state">Lesson not found.</div>;
  }

  const currentIndex = orderedLessons.findIndex(
    (item) => item.id === lesson.id,
  );

  const previousLessonId =
    currentIndex > 0
      ? orderedLessons[currentIndex - 1].id
      : null;

  const nextLessonId =
    currentIndex >= 0 &&
    currentIndex < orderedLessons.length - 1
      ? orderedLessons[currentIndex + 1].id
      : null;

  const completedLessonIds =
    progress?.lesson_progress
      .filter((item) => item.is_completed)
      .map((item) => item.lesson_id) ?? [];

  function handleCompletionChangeMB(value: boolean) {
    setCompleted(value);

    setProgress((current) => {
      if (!current) return current;

      const existingProgress = current.lesson_progress.filter(
        (item) => item.lesson_id !== lesson.id,
      );

      return {
        ...current,
        completed_lessons: Math.max(
          0,
          current.completed_lessons + (value ? 1 : -1),
        ),
        progress_percentage:
          current.total_lessons > 0
            ? (
                (Math.max(
                  0,
                  current.completed_lessons + (value ? 1 : -1),
                ) /
                  current.total_lessons) *
                100
              ).toFixed(2)
            : 0,
        lesson_progress: [
          ...existingProgress,
          ...(value
            ? [
                {
                  id: 0,
                  student_id: 0,
                  lesson_id: lesson.id,
                  course_id: course.id,
                  is_completed: true,
                  completed_at: new Date().toISOString(),
                  last_accessed_at: new Date().toISOString(),
                  created_at: new Date().toISOString(),
                  updated_at: new Date().toISOString(),
                },
              ]
            : []),
        ],
      };
    });
  }

  return (
    <CourseLearningLayoutMB
      courseId={course.id}
      courseTitle={course.title}
      sections={sections}
      lessons={lessons}
      currentLessonId={lesson.id}
      completedLessonIds={
        completed
          ? [...new Set([...completedLessonIds, lesson.id])]
          : completedLessonIds.filter((id) => id !== lesson.id)
      }
      progressPercentage={progress?.progress_percentage ?? 0}
    >
      <LessonViewerMB lesson={lesson} />

      <LessonMaterialListMB materials={materials} />

      <div className="ui-card">
        <LessonCompletionButtonMB
          lessonId={lesson.id}
          isCompleted={completed}
          onCompletionChange={handleCompletionChangeMB}
        />

        <LessonNavigationMB
          courseId={course.id}
          previousLessonId={previousLessonId}
          nextLessonId={nextLessonId}
        />

        <p>
          <Link to={`/student/courses/${course.id}/learn`}>
            Back to course overview
          </Link>
        </p>
      </div>
    </CourseLearningLayoutMB>
  );
}