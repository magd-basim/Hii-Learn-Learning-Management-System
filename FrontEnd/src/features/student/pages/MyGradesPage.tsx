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

type CourseGradesMB = {
  courseId: number;
  summary: StudentGradeSummaryMB;
};

export default function MyGradesPageMB() {
  const [courseGrades, setCourseGrades] = useState<
    CourseGradesMB[]
  >([]);

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadMyGradesMB() {
      setIsLoading(true);
      setError("");

      try {
        const enrollmentResponse = await getMyEnrollmentsMB(
          1,
          100,
          "active",
        );

        const responses = await Promise.all(
          enrollmentResponse.items.map(async (enrollment) => {
            const summary = await getMyCourseGradesMB(
              enrollment.course_id,
            );

            return {
              courseId: enrollment.course_id,
              summary,
            };
          }),
        );

        if (isMountedMB) {
          setCourseGrades(responses);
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
    return <p>Loading grades...</p>;
  }

  const allGrades: GradeMB[] = courseGrades.flatMap(
    (item) => item.summary.grades,
  );

  return (
    <section className="page-section">
      <h1>My Grades</h1>

      {error && (
        <p className="form-error">{error}</p>
      )}

      {!error && allGrades.length === 0 && (
        <p>No grades are available yet.</p>
      )}

      {courseGrades.map(({ courseId, summary }) => (
        <section
          className="data-section"
          key={courseId}
        >
          <h2>Course #{courseId}</h2>

          <div className="dashboard-stats">
            <article className="data-card">
              <h3>Total submissions</h3>
              <p>{summary.total_submissions}</p>
            </article>

            <article className="data-card">
              <h3>Graded submissions</h3>
              <p>{summary.graded_submissions}</p>
            </article>

            <article className="data-card">
              <h3>Average score</h3>
              <p>
                {summary.average_score ?? "Not available"}
              </p>
            </article>
          </div>

          {summary.grades.map((grade) => (
            <article
              className="data-card"
              key={grade.id}
            >
              <h3>
                Submission #{grade.submission_id}
              </h3>

              <p>Score: {grade.score}</p>

              <p>
                Instructor feedback:{" "}
                {grade.feedback || "No feedback"}
              </p>

              <p>
                Graded at:{" "}
                {new Date(
                  grade.graded_at,
                ).toLocaleString()}
              </p>
            </article>
          ))}
        </section>
      ))}
    </section>
  );
}
