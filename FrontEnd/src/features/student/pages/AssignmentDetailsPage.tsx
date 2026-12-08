import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import {
  getStudentAssignmentDetailsMB,
  getMyAssignmentSubmissionsMB,
} from "../api/studentApi";

import type {
  AssignmentMB,
  SubmissionMB,
} from "../types/studentTypes";

import { handleApiErrorMB } from "../../../lib/axios";

export default function AssignmentDetailsPageMB() {
  const { assignmentId } = useParams<{
    assignmentId: string;
  }>();

  const [assignment, setAssignment] =
    useState<AssignmentMB | null>(null);

  const [submissions, setSubmissions] = useState<
    SubmissionMB[]
  >([]);

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadAssignmentDetailsMB() {
      if (!assignmentId) {
        setError("Assignment ID is missing.");
        setIsLoading(false);
        return;
      }

      try {
        const [assignmentResponse, submissionResponse] =
          await Promise.all([
            getStudentAssignmentDetailsMB(
              Number(assignmentId),
            ),
            getMyAssignmentSubmissionsMB(
              Number(assignmentId),
              1,
              100,
            ),
          ]);

        if (isMountedMB) {
          setAssignment(assignmentResponse);
          setSubmissions(submissionResponse.items);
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

    void loadAssignmentDetailsMB();

    return () => {
      isMountedMB = false;
    };
  }, [assignmentId]);

  if (isLoading) {
    return <p>Loading assignment details...</p>;
  }

  if (!assignment) {
    return (
      <section className="page-section">
        <p className="form-error">
          {error || "Assignment not found."}
        </p>
      </section>
    );
  }

  const latestSubmission = [...submissions].sort(
    (first, second) =>
      second.attempt_number - first.attempt_number,
  )[0];

  return (
    <section className="page-section">
      <h1>{assignment.title}</h1>

      {error && (
        <p className="form-error">{error}</p>
      )}

      <article className="data-card">
        <h2>Assignment information</h2>

        <p>{assignment.description}</p>

        <h3>Instructions</h3>
        <p>{assignment.instructions}</p>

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
          Late submissions:{" "}
          {assignment.allow_late_submission ? "Allowed" : "Not allowed"}
        </p>

        <p>
          Resubmission:{" "}
          {assignment.allow_resubmission ? "Allowed" : "Not allowed"}
        </p>

        <p>Maximum attempts: {assignment.max_attempts}</p>

        <p>Current attempts: {submissions.length}</p>
      </article>

      <article className="data-card">
        <h2>Latest submission</h2>

        {!latestSubmission ? (
          <p>No submission has been made.</p>
        ) : (
          <>
            <p>
              Attempt: {latestSubmission.attempt_number}
            </p>

            <p>Status: {latestSubmission.status}</p>

            <p>
              Submitted at:{" "}
              {new Date(
                latestSubmission.submitted_at,
              ).toLocaleString()}
            </p>

            <p>
              Late: {latestSubmission.is_late ? "Yes" : "No"}
            </p>

            <Link
              to={`/student/assignments/${assignment.id}/submissions`}
            >
              View my submissions
            </Link>
          </>
        )}
      </article>

      <div className="form-actions">
        <Link
          to={`/student/assignments/${assignment.id}/submit`}
        >
          Submit assignment
        </Link>

        <Link to="/student/assignments">
          Back to assignments
        </Link>
      </div>
    </section>
  );
}
