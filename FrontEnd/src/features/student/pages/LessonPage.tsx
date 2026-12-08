import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { handleApiErrorMB } from "../../../lib/axios";

import {
  getEnrolledCourseDetailsMB,
  getStudentCourseProgressMB,
  getStudentCourseSectionsMB,
  getStudentSectionLessonsMB,
  getStudentLessonDetailsMB,
  getStudentLessonMaterialsMB,
  recordLessonAccessMB,
} from "../api/studentApi";

import type {
  CourseMB,
  CourseSectionMB,
  LessonMB,
} from "../../courses/types/courseTypes";

import type {
  LessonProgressMB,
  StudentLearningOverviewMB,
  LessonMaterialMB,
} from "../types/studentTypes";

import CourseLearningLayoutMB from "../components/CourseLearningLayout";
import LessonViewerMB from "../components/LessonViewer";
import LessonNavigationMB from "../components/LessonNavigation";
import LessonMaterialListMB from "../components/LessonMaterialList";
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
    let isMountedMB = true;

    async function loadLessonPageMB() {
      const courseNumber = Number(courseId);
      const lessonNumber = Number(lessonId);

      if (
        !courseId ||
        !lessonId ||
        !Number.isInteger(courseNumber) ||
        courseNumber <= 0 ||
        !Number.isInteger(lessonNumber) ||
        lessonNumber <= 0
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
          lessonResponse,
        ] = await Promise.all([
          getEnrolledCourseDetailsMB(courseNumber),
          getStudentCourseSectionsMB(courseNumber),
          getStudentLessonDetailsMB(lessonNumber),
        ]);

        const lessonBelongsToCourse =
          sectionsResponse.some(
            (section) =>
              section.id === lessonResponse.section_id,
          );

        if (!lessonBelongsToCourse) {
          throw new Error(
            "This lesson does not belong to this course.",
          );
        }

        const lessonResponses = await Promise.all(
          sectionsResponse.map((section) =>
            getStudentSectionLessonsMB(section.id),
          ),
        );

        const allLessons = lessonResponses.flat();

        await recordLessonAccessMB(lessonNumber);

        const [
          materialResponse,
          progressResponse,
        ] = await Promise.all([
          getStudentLessonMaterialsMB(lessonNumber),
          getStudentCourseProgressMB(courseNumber),
        ]);

        if (!isMountedMB) {
          return;
        }

        setCourse(courseResponse);
        setSections(sectionsResponse);
        setLessons(allLessons);
        setLesson(lessonResponse);
        setMaterials(materialResponse);
        setProgress(progressResponse);

        setCompleted(
          progressResponse.lesson_progress.some(
            (item) =>
              item.lesson_id === lessonNumber &&
              item.is_completed,
          ),
        );
      } catch (requestError) {
        if (isMountedMB) {
          setError(handleApiErrorMB(requestError));
        }
      } finally {
        if (isMountedMB) {
          setLoading(false);
        }
      }
    }

    void loadLessonPageMB();

    return () => {
      isMountedMB = false;
    };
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
    return (
      <div className="page-loading">
        Loading lesson...
      </div>
    );
  }

  if (error) {
    return (
      <div className="error-state">
        {error}
      </div>
    );
  }

  if (!course || !lesson || !progress) {
    return (
      <div className="empty-state">
        Lesson not found.
      </div>
    );
  }

  const currentLessonId = lesson.id;

  const currentIndex = orderedLessons.findIndex(
    (item) => item.id === currentLessonId,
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
    progress.lesson_progress
      .filter((item) => item.is_completed)
      .map((item) => item.lesson_id);

  function handleCompletionChangeMB(
    updatedProgress: LessonProgressMB,
  ) {
    const wasCompleted = completed;
    const isNowCompleted = updatedProgress.is_completed;

    setCompleted(isNowCompleted);

    setProgress((current) => {
      if (!current) {
        return current;
      }

      const completionChange =
        isNowCompleted && !wasCompleted
          ? 1
          : !isNowCompleted && wasCompleted
            ? -1
            : 0;

      const completedLessons = Math.max(
        0,
        current.completed_lessons + completionChange,
      );

      const remainingProgress =
        current.lesson_progress.filter(
          (item) => item.lesson_id !== currentLessonId,
        );

      return {
        ...current,
        completed_lessons: completedLessons,
        progress_percentage:
          current.total_lessons > 0
            ? Number(
                (
                  (completedLessons / current.total_lessons) *
                  100
                ).toFixed(2),
              )
            : 0,
        lesson_progress: isNowCompleted
          ? [...remainingProgress, updatedProgress]
          : remainingProgress,
      };
    });
  }

  return (
    <CourseLearningLayoutMB
      courseId={course.id}
      courseTitle={course.title}
      sections={sections}
      lessons={lessons}
      currentLessonId={currentLessonId}
      completedLessonIds={
        completed
          ? [...new Set([...completedLessonIds, currentLessonId])]
          : completedLessonIds.filter(
              (id) => id !== currentLessonId,
            )
      }
      progressPercentage={progress.progress_percentage}
    >
      <LessonViewerMB lesson={lesson} />

      <LessonMaterialListMB materials={materials} />

      <div className="ui-card">
        <LessonCompletionButtonMB
          lessonId={currentLessonId}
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