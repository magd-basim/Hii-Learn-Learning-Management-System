import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import {
  getMyAssignmentSubmissionsMB,
  getMySubmissionGradeMB,
} from "../api/studentApi";

import type {
  GradeMB,
  SubmissionMB,
} from "../types/studentTypes";

import { handleApiErrorMB } from "../../../lib/axios";

type SubmissionGradeItemMB = {
  submission: SubmissionMB;
  grade: GradeMB | null;
};

export default function MySubmissionsPageMB() {
  const { assignmentId } = useParams<{
    assignmentId: string;
  }>();

  const [items, setItems] = useState<
    SubmissionGradeItemMB[]
  >([]);

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadMySubmissionsMB() {
      if (!assignmentId) {
        setError("Assignment ID is missing.");
        setIsLoading(false);
        return;
      }

      setIsLoading(true);
      setError("");

      try {
        const response = await getMyAssignmentSubmissionsMB(
          Number(assignmentId),
          1,
          100,
        );

        const submissionItems = await Promise.all(
          response.items.map(async (submission) => {
            if (submission.status !== "graded") {
              return {
                submission,
                grade: null,
              };
            }

            try {
              const grade = await getMySubmissionGradeMB(
                submission.id,
              );

              return {
                submission,
                grade,
              };
            } catch {
              return {
                submission,
                grade: null,
              };
            }
          }),
        );

        if (isMountedMB) {
          setItems(submissionItems);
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

    void loadMySubmissionsMB();

    return () => {
      isMountedMB = false;
    };
  }, [assignmentId]);

  if (isLoading) {
    return <p>Loading submissions...</p>;
  }

  return (
    <section className="page-section">
      <h1>My Submissions</h1>

      {error && (
        <p className="form-error">{error}</p>
      )}

      {!error && items.length === 0 && (
        <p>No submissions found for this assignment.</p>
      )}

      <div className="data-list">
        {items.map(({ submission, grade }) => (
          <article
            className="data-card"
            key={submission.id}
          >
            <h2>Attempt #{submission.attempt_number}</h2>

            <p>Status: {submission.status}</p>

            <p>
              Submitted at:{" "}
              {new Date(
                submission.submitted_at,
              ).toLocaleString()}
            </p>

            <p>
              Late submission:{" "}
              {submission.is_late ? "Yes" : "No"}
            </p>

            <p>
              Answer:{" "}
              {submission.text_answer || "No text answer"}
            </p>

            {grade && (
              <>
                <h3>Grade</h3>
                <p>Score: {grade.score}</p>
                <p>
                  Feedback: {grade.feedback || "No feedback"}
                </p>
                <p>
                  Graded at:{" "}
                  {new Date(
                    grade.graded_at,
                  ).toLocaleString()}
                </p>
              </>
            )}
          </article>
        ))}
      </div>

      <Link to={`/student/assignments/${assignmentId}`}>
        Back to assignment
      </Link>
    </section>
  );
}
