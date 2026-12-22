import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { getStudentLearningOverviewMB } from "../api/studentApi";

import type {
  StudentLearningOverviewMB,
} from "../types/studentTypes";

import { handleApiErrorMB } from "../../../lib/axios";

import "../student-workspace.css";

function formatDateMB(value: string | null): string {
  if (!value) {
    return "No activity recorded";
  }

  const dateMB = new Date(value);

  if (Number.isNaN(dateMB.getTime())) {
    return "Date unavailable";
  }

  return dateMB.toLocaleString();
}

function normalizeProgressMB(value: number | string): number {
  const percentageMB = Number(value);

  if (!Number.isFinite(percentageMB)) {
    return 0;
  }

  return Math.min(100, Math.max(0, percentageMB));
}

export default function StudentProgressPageMB() {
  const [courses, setCourses] = useState<
    StudentLearningOverviewMB[]
  >([]);

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadStudentProgressMB() {
      setIsLoading(true);
      setError("");

      try {
        const responseMB =
          await getStudentLearningOverviewMB();

        if (isMountedMB) {
          setCourses(
            [...responseMB].sort(
              (firstMB, secondMB) =>
                normalizeProgressMB(
                  secondMB.progress_percentage,
                ) -
                normalizeProgressMB(
                  firstMB.progress_percentage,
                ),
            ),
          );
        }
      } catch (requestError) {
        if (isMountedMB) {
          setError(handleApiErrorMB(requestError));
        }
      } finally {
        if (isMountedMB) {
          setIsLoading(false);
        }
      }
    }

    void loadStudentProgressMB();

    return () => {
      isMountedMB = false;
    };
  }, []);

  const totalLessonsMB = courses.reduce(
    (totalMB, courseMB) =>
      totalMB + courseMB.total_lessons,
    0,
  );

  const completedLessonsMB = courses.reduce(
    (totalMB, courseMB) =>
      totalMB + courseMB.completed_lessons,
    0,
  );

  const overallProgressMB =
    totalLessonsMB > 0
      ? Math.round(
          (completedLessonsMB / totalLessonsMB) * 100,
        )
      : 0;

  if (isLoading) {
    return (
      <section className="student-page">
        <header className="student-page-heading">
          <div>
            <span className="student-eyebrow">
              LEARNING ANALYTICS
            </span>

            <h1>My learning progress</h1>

            <p>
              Preparing your course progress...
            </p>
          </div>
        </header>

        <div
          className="student-course-grid"
          aria-label="Loading learning progress"
          aria-busy="true"
        >
          {Array.from({ length: 3 }).map((_, indexMB) => (
            <div
              className="student-course-card student-skeleton-card"
              key={indexMB}
            >
              <span />
              <span />
              <span />
            </div>
          ))}
        </div>
      </section>
    );
  }

  return (
    <section className="student-page">
      <header className="student-page-heading">
        <div>
          <span className="student-eyebrow">
            LEARNING ANALYTICS
          </span>

          <h1>My learning progress</h1>

          <p>
            Track completed lessons and monitor your progress
            across enrolled courses.
          </p>
        </div>

        <Link
          className="student-secondary-action"
          to="/student/courses"
        >
          My courses
        </Link>
      </header>

      {error && (
        <div className="student-alert" role="alert">
          <strong>Progress could not be loaded.</strong>
          <p>{error}</p>
        </div>
      )}

      <section
        className="student-stats-grid"
        aria-label="Overall learning statistics"
      >
        <article className="student-stat-card">
          <span
            className="student-stat-symbol"
            aria-hidden="true"
          >
            C
          </span>

          <div>
            <p>Courses tracked</p>
            <strong>{courses.length}</strong>
          </div>
        </article>

        <article className="student-stat-card">
          <span
            className="student-stat-symbol"
            aria-hidden="true"
          >
            L
          </span>

          <div>
            <p>Completed lessons</p>
            <strong>{completedLessonsMB}</strong>
          </div>
        </article>

        <article className="student-stat-card">
          <span
            className="student-stat-symbol"
            aria-hidden="true"
          >
            T
          </span>

          <div>
            <p>Total lessons</p>
            <strong>{totalLessonsMB}</strong>
          </div>
        </article>

        <article className="student-stat-card student-stat-card-accent">
          <span
            className="student-stat-symbol"
            aria-hidden="true"
          >
            %
          </span>

          <div>
            <p>Overall progress</p>
            <strong>{overallProgressMB}%</strong>
          </div>
        </article>
      </section>

      {!error && courses.length === 0 ? (
        <div className="student-empty-state">
          <span aria-hidden="true">P</span>

          <h2>No learning progress yet</h2>

          <p>
            Your course progress will appear here after you
            start learning in an active course.
          </p>

          <Link
            className="student-primary-action"
            to="/courses"
          >
            Browse courses
          </Link>
        </div>
      ) : (
        <section className="student-content-section">
          <div className="student-section-heading">
            <div>
              <h2>Progress by course</h2>

              <p>
                Your completion status for each course.
              </p>
            </div>
          </div>

          <div className="student-course-grid">
            {courses.map((courseMB) => {
              const percentageMB = normalizeProgressMB(
                courseMB.progress_percentage,
              );

              const isCompletedMB =
                courseMB.total_lessons > 0 &&
                courseMB.completed_lessons >=
                  courseMB.total_lessons;

              return (
                <article
                  className="student-course-card"
                  key={courseMB.course_id}
                >
                  <div className="student-course-card-content">
                    <div className="student-course-card-top">
                      <span className="student-course-label">
                        COURSE PROGRESS
                      </span>

                      <span className="student-course-progress-value">
                        {percentageMB}%
                      </span>
                    </div>

                    <h2>{courseMB.course_title}</h2>

                    <div
                      className="student-progress-track"
                      role="progressbar"
                      aria-label={`${courseMB.course_title} completion`}
                      aria-valuemin={0}
                      aria-valuemax={100}
                      aria-valuenow={percentageMB}
                    >
                      <span
                        className="student-progress-fill"
                        style={{
                          width: `${percentageMB}%`,
                        }}
                      />
                    </div>

                    <div className="student-course-progress-meta">
                      <span>
                        {courseMB.completed_lessons} of{" "}
                        {courseMB.total_lessons} lessons completed
                      </span>
                    </div>

                    <div className="student-course-details">
                      <span>
                        Status:{" "}
                        <strong>
                          {isCompletedMB
                            ? "Completed"
                            : percentageMB > 0
                              ? "In progress"
                              : "Not started"}
                        </strong>
                      </span>
                    </div>

                    <div className="student-progress-block">
                      <span className="student-course-label">
                        LAST ACCESSED LESSON
                      </span>

                      <strong>
                        {courseMB.last_accessed_lesson_title ??
                          "No lesson accessed yet"}
                      </strong>

                      <p>
                        {formatDateMB(
                          courseMB.last_accessed_at,
                        )}
                      </p>
                    </div>

                    <Link
                      className="student-card-action"
                      to={`/student/courses/${courseMB.course_id}/learn`}
                    >
                      {percentageMB > 0
                        ? "Continue learning"
                        : "Start learning"}
                    </Link>
                  </div>
                </article>
              );
            })}
          </div>
        </section>
      )}
    </section>
  );
}