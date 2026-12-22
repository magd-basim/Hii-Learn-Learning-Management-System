import { useEffect, useState } from "react";

import {
  getMyEnrollmentsMB,
  getMyCourseGradesMB,
} from "../api/studentApi";

import type {
  GradeMB,
  StudentGradeSummaryMB,
} from "../types/studentTypes";

import { handleApiErrorMB } from "../../../lib/axios";

import "../student-workspace.css";

type CourseGradesMB = {
  courseId: number;
  summary: StudentGradeSummaryMB;
};

function formatGradeDateMB(value: string): string {
  const dateMB = new Date(value);

  if (Number.isNaN(dateMB.getTime())) {
    return "Date unavailable";
  }

  return dateMB.toLocaleString();
}

function normalizeScoreMB(value: number | string): string {
  const scoreMB = Number(value);

  if (!Number.isFinite(scoreMB)) {
    return String(value);
  }

  return Number.isInteger(scoreMB)
    ? String(scoreMB)
    : scoreMB.toFixed(2);
}

export default function MyGradesPageMB() {
  const [courseGrades, setCourseGrades] = useState<
    CourseGradesMB[]
  >([]);

  const [failedCourseCount, setFailedCourseCount] =
    useState(0);

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadMyGradesMB() {
      setIsLoading(true);
      setError("");

      try {
        const enrollmentResponseMB =
          await getMyEnrollmentsMB(1, 100);

        const courseResultsMB = await Promise.allSettled(
          enrollmentResponseMB.items.map(
            async (enrollmentMB) => {
              const summaryMB = await getMyCourseGradesMB(
                enrollmentMB.course_id,
              );

              return {
                courseId: enrollmentMB.course_id,
                summary: summaryMB,
              };
            },
          ),
        );

        const successfulResultsMB: CourseGradesMB[] = [];

        let failedCountMB = 0;

        for (const resultMB of courseResultsMB) {
          if (resultMB.status === "fulfilled") {
            successfulResultsMB.push(resultMB.value);
          } else {
            failedCountMB += 1;
          }
        }

        successfulResultsMB.sort(
          (firstMB, secondMB) =>
            firstMB.courseId - secondMB.courseId,
        );

        if (isMountedMB) {
          setCourseGrades(successfulResultsMB);
          setFailedCourseCount(failedCountMB);

          if (
            failedCountMB > 0 &&
            successfulResultsMB.length === 0
          ) {
            setError(
              "Grades could not be retrieved for your enrolled courses.",
            );
          }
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

    void loadMyGradesMB();

    return () => {
      isMountedMB = false;
    };
  }, []);

  if (isLoading) {
    return (
      <section className="student-page">
        <header className="student-page-heading">
          <div>
            <span className="student-eyebrow">
              ACADEMIC RESULTS
            </span>

            <h1>My grades</h1>

            <p>Loading your academic results...</p>
          </div>
        </header>

        <div
          className="student-course-grid"
          aria-label="Loading grades"
          aria-busy="true"
        >
          {Array.from({ length: 2 }).map((_, indexMB) => (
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

  const allGradesMB: GradeMB[] = courseGrades
    .flatMap((itemMB) => itemMB.summary.grades)
    .sort(
      (firstMB, secondMB) =>
        new Date(secondMB.graded_at).getTime() -
        new Date(firstMB.graded_at).getTime(),
    );

  const totalSubmissionsMB = courseGrades.reduce(
    (totalMB, itemMB) =>
      totalMB + itemMB.summary.total_submissions,
    0,
  );

  const totalGradedSubmissionsMB = courseGrades.reduce(
    (totalMB, itemMB) =>
      totalMB + itemMB.summary.graded_submissions,
    0,
  );

  const availableAverageValuesMB = courseGrades
    .map((itemMB) => itemMB.summary.average_score)
    .filter(
      (scoreMB): scoreMB is number | string =>
        scoreMB !== null &&
        Number.isFinite(Number(scoreMB)),
    )
    .map((scoreMB) => Number(scoreMB));

  const overallAverageMB =
    availableAverageValuesMB.length > 0
      ? (
          availableAverageValuesMB.reduce(
            (totalMB, scoreMB) => totalMB + scoreMB,
            0,
          ) / availableAverageValuesMB.length
        ).toFixed(2)
      : null;

  return (
    <section className="student-page">
      <header className="student-page-heading">
        <div>
          <span className="student-eyebrow">
            ACADEMIC RESULTS
          </span>

          <h1>My grades</h1>

          <p>
            Review your graded submissions and instructor feedback
            across your enrolled courses.
          </p>
        </div>
      </header>

      {error && (
        <div className="student-alert" role="alert">
          <strong>Some grade information is unavailable.</strong>
          <p>{error}</p>
        </div>
      )}

      {failedCourseCount > 0 && courseGrades.length > 0 && (
        <div className="student-alert" role="status">
          <strong>
            Some course results could not be loaded.
          </strong>

          <p>
            {failedCourseCount} course result request(s) failed.
            The available grades are still displayed below.
          </p>
        </div>
      )}

      <section
        className="student-stats-grid"
        aria-label="Academic summary"
      >
        <article className="student-stat-card">
          <span
            className="student-stat-symbol"
            aria-hidden="true"
          >
            S
          </span>

          <div>
            <p>Total submissions</p>
            <strong>{totalSubmissionsMB}</strong>
          </div>
        </article>

        <article className="student-stat-card">
          <span
            className="student-stat-symbol"
            aria-hidden="true"
          >
            G
          </span>

          <div>
            <p>Graded submissions</p>
            <strong>{totalGradedSubmissionsMB}</strong>
          </div>
        </article>

        <article className="student-stat-card">
          <span
            className="student-stat-symbol"
            aria-hidden="true"
          >
            C
          </span>

          <div>
            <p>Courses with results</p>
            <strong>
              {
                courseGrades.filter(
                  (itemMB) =>
                    itemMB.summary.grades.length > 0,
                ).length
              }
            </strong>
          </div>
        </article>

        <article className="student-stat-card student-stat-card-accent">
          <span
            className="student-stat-symbol"
            aria-hidden="true"
          >
            A
          </span>

          <div>
            <p>Average course score</p>
            <strong>
              {overallAverageMB ?? "—"}
            </strong>
          </div>
        </article>
      </section>

      {courseGrades.length === 0 ? (
        <div className="student-empty-state">
          <span aria-hidden="true">G</span>

          <h2>No grades available yet</h2>

          <p>
            Your grades and instructor feedback will appear
            here after your submissions have been evaluated.
          </p>
        </div>
      ) : (
        <section className="student-content-section">
          <div className="student-section-heading">
            <div>
              <h2>Results by course</h2>

              <p>
                Course summaries and individual graded submissions.
              </p>
            </div>
          </div>

          <div className="student-course-grid">
            {courseGrades.map(({ courseId, summary }) => {
              const courseGradesMB = [...summary.grades].sort(
                (firstMB, secondMB) =>
                  new Date(secondMB.graded_at).getTime() -
                  new Date(firstMB.graded_at).getTime(),
              );

              return (
                <article
                  className="student-course-card"
                  key={courseId}
                >
                  <div className="student-course-card-content">
                    <div className="student-course-card-top">
                      <span className="student-course-label">
                        COURSE RESULTS
                      </span>

                      <span className="student-course-progress-value">
                        {summary.average_score === null
                          ? "No average"
                          : normalizeScoreMB(
                              summary.average_score,
                            )}
                      </span>
                    </div>

                    <h2>Course #{courseId}</h2>

                    <div className="student-course-details">
                      <span>
                        Submissions:{" "}
                        <strong>
                          {summary.total_submissions}
                        </strong>
                      </span>

                      <span>
                        Graded:{" "}
                        <strong>
                          {summary.graded_submissions}
                        </strong>
                      </span>
                    </div>

                    <div className="student-progress-block">
                      <span className="student-course-label">
                        GRADED SUBMISSIONS
                      </span>

                      <div
                        className="student-progress-track"
                        role="progressbar"
                        aria-label={`Course ${courseId} graded submissions`}
                        aria-valuemin={0}
                        aria-valuemax={
                          summary.total_submissions
                        }
                        aria-valuenow={
                          Math.min(
                            summary.total_submissions,
                            summary.graded_submissions,
                          )
                        }
                      >
                        <span
                          className="student-progress-fill"
                          style={{
                            width: `${
                              summary.total_submissions > 0
                                ? Math.min(
                                    100,
                                    (summary.graded_submissions /
                                      summary.total_submissions) *
                                      100,
                                  )
                                : 0
                            }%`,
                          }}
                        />
                      </div>
                    </div>

                    {courseGradesMB.length === 0 ? (
                      <div className="student-inline-empty">
                        <strong>No graded submissions.</strong>

                        <span>
                          Results will appear here after grading.
                        </span>
                      </div>
                    ) : (
                      <div className="student-record-list">
                        {courseGradesMB.map((gradeMB) => (
                          <article
                            className="student-record-row"
                            key={gradeMB.id}
                          >
                            <div>
                              <h3>
                                Submission #{gradeMB.submission_id}
                              </h3>

                              <p>
                                {formatGradeDateMB(
                                  gradeMB.graded_at,
                                )}
                              </p>

                              {gradeMB.feedback && (
                                <p>{gradeMB.feedback}</p>
                              )}
                            </div>

                            <div className="student-grade-result">
                              <strong>
                                {normalizeScoreMB(
                                  gradeMB.score,
                                )}
                              </strong>

                              <span>Score</span>
                            </div>
                          </article>
                        ))}
                      </div>
                    )}
                  </div>
                </article>
              );
            })}
          </div>
        </section>
      )}

      {allGradesMB.length > 0 && (
        <section className="student-content-section">
          <div className="student-section-heading">
            <div>
              <h2>Latest graded submissions</h2>

              <p>
                Your most recently evaluated work across courses.
              </p>
            </div>
          </div>

          <div className="student-record-list">
            {allGradesMB.slice(0, 10).map((gradeMB) => (
              <article
                className="student-record-row"
                key={gradeMB.id}
              >
                <div>
                  <h3>
                    Submission #{gradeMB.submission_id}
                  </h3>

                  <p>
                    Graded {formatGradeDateMB(gradeMB.graded_at)}
                  </p>
                </div>

                <div className="student-grade-result">
                  <strong>
                    {normalizeScoreMB(gradeMB.score)}
                  </strong>

                  <span>Score</span>
                </div>
              </article>
            ))}
          </div>
        </section>
      )}
    </section>
  );
}