
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import {
  handleApiErrorMB,
} from "../../../lib/axios";

import {
  getEnrolledCourseDetailsMB,
  getStudentCourseProgressMB,
  getStudentCourseSectionsMB,
  getStudentSectionLessonsMB,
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

export default function LearningPageMB() {
  const { courseId } = useParams();

  const [course, setCourse] = useState<CourseMB | null>(null);
  const [sections, setSections] = useState<CourseSectionMB[]>([]);
  const [lessons, setLessons] = useState<LessonMB[]>([]);

  const [progress, setProgress] =
    useState<StudentLearningOverviewMB | null>(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let isMountedMB = true;

    async function loadLearningContentMB() {
      if (
        !courseId ||
        !Number.isInteger(Number(courseId)) ||
        Number(courseId) <= 0
      ) {
        setError("Invalid course identifier.");
        setLoading(false);
        return;
      }

      try {
        setLoading(true);
        setError("");

        const courseNumber = Number(courseId);

        const [
          courseResponse,
          sectionsResponse,
          progressResponse,
        ] = await Promise.all([
          getEnrolledCourseDetailsMB(courseNumber),
          getStudentCourseSectionsMB(courseNumber),
          getStudentCourseProgressMB(courseNumber),
        ]);

        const lessonResponses = await Promise.all(
          sectionsResponse.map((section) =>
            getStudentSectionLessonsMB(section.id),
          ),
        );

        if (!isMountedMB) return;

        setCourse(courseResponse);
        setSections(sectionsResponse);
        setLessons(lessonResponses.flat());
        setProgress(progressResponse);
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

    void loadLearningContentMB();

    return () => {
      isMountedMB = false;
    };
  }, [courseId]);

  if (loading) {
    return (
      <div className="page-loading">
        Loading course content...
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

  if (!course) {
    return (
      <div className="empty-state">
        Course not found.
      </div>
    );
  }

  const completedLessonIds =
    progress?.lesson_progress
      .filter((item) => item.is_completed)
      .map((item) => item.lesson_id) ?? [];

  const lastAccessedLesson = progress?.last_accessed_lesson_id
    ? lessons.find(
        (lesson) =>
          lesson.id === progress.last_accessed_lesson_id,
      )
    : null;

  const firstAvailableLesson = [...lessons].sort(
    (first, second) =>
      first.position - second.position,
  )[0];

  const continueLesson =
    lastAccessedLesson ?? firstAvailableLesson;

  return (
    <CourseLearningLayoutMB
      courseId={course.id}
      courseTitle={course.title}
      sections={sections}
      lessons={lessons}
      completedLessonIds={completedLessonIds}
      progressPercentage={
        progress?.progress_percentage ?? 0
      }
    >
      <section className="ui-card">
        <h1>{course.title}</h1>

        <p>
          {course.short_description || course.description}
        </p>

        {continueLesson ? (
          <Link
            className="ui-button"
            to={`/student/courses/${course.id}/lessons/${continueLesson.id}`}
          >
            Continue learning
          </Link>
        ) : (
          <p>No lessons are currently available.</p>
        )}
      </section>
    </CourseLearningLayoutMB>
  );
}
