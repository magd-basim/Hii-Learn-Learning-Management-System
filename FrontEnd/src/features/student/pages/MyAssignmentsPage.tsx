import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  getMyEnrollmentsMB,
  getStudentAssignmentsForCourseMB,
  getMyAssignmentSubmissionsMB,
} from "../api/studentApi";

import type {
  AssignmentMB,
  SubmissionMB,
} from "../types/studentTypes";

import { handleApiErrorMB } from "../../../lib/axios";

type StudentAssignmentItemMB = {
  assignment: AssignmentMB;
  submissions: SubmissionMB[];
};

export default function MyAssignmentsPageMB() {
  const [items, setItems] = useState<StudentAssignmentItemMB[]>([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadStudentAssignmentsMB() {
      setIsLoading(true);
      setError("");

      try {
        const enrollments = await getMyEnrollmentsMB(
          1,
          100,
          "active",
        );

        const courseAssignmentResponses = await Promise.all(
          enrollments.items.map((enrollment) =>
            getStudentAssignmentsForCourseMB(
              enrollment.course_id,
              1,
              100,
            ),
          ),
        );

        const assignments = courseAssignmentResponses
          .flatMap((response) => response.items)
          .filter(
            (assignment) => assignment.status === "published",
          );

        const assignmentItems = await Promise.all(
          assignments.map(async (assignment) => {
            const response =
              await getMyAssignmentSubmissionsMB(
                assignment.id,
                1,
                100,
              );

            return {
              assignment,
              submissions: response.items,
            };
          }),
        );

        if (isMountedMB) {
          setItems(assignmentItems);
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

    void loadStudentAssignmentsMB();

    return () => {
      isMountedMB = false;
    };
  }, []);

  if (isLoading) {
    return <p>Loading assignments...</p>;
  }

  return (
    <section className="page-section">
      <h1>My Assignments</h1>

      {error && (
        <p className="form-error">{error}</p>
      )}

      {!error && items.length === 0 && (
        <p>No published assignments are available.</p>
      )}

      <div className="data-list">
        {items.map(({ assignment, submissions }) => {
          const latestSubmission = [...submissions].sort(
            (first, second) =>
              second.attempt_number - first.attempt_number,
          )[0];

          const isSubmitted =
            latestSubmission !== undefined &&
            latestSubmission.status !== "returned";

          const isLate =
            latestSubmission?.is_late ?? false;

          return (
            <article
              className="data-card"
              key={assignment.id}
            >
              <h2>{assignment.title}</h2>

              <p>{assignment.description}</p>

              <p>
                Maximum score: {assignment.max_score}
              </p>

              <p>
                Due date:{" "}
                {assignment.due_date
                  ? new Date(
                      assignment.due_date,
                    ).toLocaleString()
                  : "No deadline"}
              </p>

              <p>
                Attempts: {submissions.length} /{" "}
                {assignment.max_attempts}
              </p>

              <p>
                Submission status:{" "}
                {isSubmitted
                  ? latestSubmission.status
                  : "Not submitted"}
              </p>

              {isLate && (
                <p className="form-error">
                  Latest submission was late.
                </p>
              )}

              <div className="form-actions">
                <Link
                  to={`/student/assignments/${assignment.id}`}
                >
                  View details
                </Link>

                <Link
                  to={`/student/assignments/${assignment.id}/submit`}
                >
                  {isSubmitted
                    ? "View or update submission"
                    : "Submit assignment"}
                </Link>
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}
