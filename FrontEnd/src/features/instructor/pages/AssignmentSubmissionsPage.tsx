import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import type { SubmissionMB } from "../types/instructorTypes";
import { getAssignmentSubmissionsMB } from "../api/instructorApi";
import { handleApiErrorMB } from "../../../lib/axios";

export default function AssignmentSubmissionsPageMB() {
  const { assignmentId } = useParams<{
    assignmentId: string;
  }>();

  const [submissions, setSubmissions] = useState<SubmissionMB[]>([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadSubmissionsMB() {
      if (!assignmentId) return;

      try {
        const response = await getAssignmentSubmissionsMB(
          Number(assignmentId),
        );

        if (isMountedMB) {
          setSubmissions(response.items);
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

    void loadSubmissionsMB();

    return () => {
      isMountedMB = false;
    };
  }, [assignmentId]);

  if (isLoading) return <p>Loading submissions...</p>;

  return (
    <section className="page-section">
      <h1>Assignment Submissions</h1>

      {error && <p className="form-error">{error}</p>}

      {submissions.length === 0 ? (
        <p>No submissions were returned.</p>
      ) : (
        submissions.map((submission) => (
          <article className="data-card" key={submission.id}>
            <h2>Submission #{submission.id}</h2>
            <p>Student ID: {submission.student_id}</p>
            <p>Attempt: {submission.attempt_number}</p>
            <p>Status: {submission.status}</p>
            <p>Late: {submission.is_late ? "Yes" : "No"}</p>
            <p>
              Submitted: {new Date(
                submission.submitted_at,
              ).toLocaleString()}
            </p>

            <Link
              to={`/instructor/submissions/${submission.id}/grade`}
            >
              Review and grade
            </Link>
          </article>
        ))
      )}
    </section>
  );
}
