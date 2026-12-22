import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import type {
  AssignmentMB,
  SubmissionMB,
} from "../types/instructorTypes";

import {
  getAssignmentDetailsMB,
  getAssignmentSubmissionsMB,
} from "../api/instructorApi";

import {
  getCurrentUserPermissionsMB,
} from "../../auth/api/authApi";

import SubmissionStatusBadgeMB from "../components/SubmissionStatusBadge";

import { handleApiErrorMB } from "../../../lib/axios";

const PAGE_SIZE_MB = 20;

export default function AssignmentSubmissionsPageMB() {
  const { assignmentId } = useParams<{
    assignmentId: string;
  }>();

  const normalizedAssignmentIdMB = Number(assignmentId);

  const [assignment, setAssignment] =
    useState<AssignmentMB | null>(null);

  const [submissions, setSubmissions] =
    useState<SubmissionMB[]>([]);

  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(0);
  const [totalSubmissions, setTotalSubmissions] = useState(0);

  const [canGradeMB, setCanGradeMB] = useState(false);

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadSubmissionsMB() {
      if (
        !assignmentId ||
        !Number.isInteger(normalizedAssignmentIdMB) ||
        normalizedAssignmentIdMB <= 0
      ) {
        setError("Invalid assignment identifier.");
        setIsLoading(false);
        return;
      }

      setIsLoading(true);
      setError("");

      try {
        const assignmentResponseMB =
          await getAssignmentDetailsMB(
            normalizedAssignmentIdMB,
          );

        const permissionItemsMB =
          await getCurrentUserPermissionsMB(
            "course",
            assignmentResponseMB.course_id,
          );

        const permissionCodesMB = permissionItemsMB.map(
          (permissionMB) => permissionMB.code,
        );

        if (!permissionCodesMB.includes("submission.read")) {
          throw new Error(
            "You do not have permission to view submissions for this course.",
          );
        }

        const submissionResponseMB =
          await getAssignmentSubmissionsMB(
            normalizedAssignmentIdMB,
            page,
            PAGE_SIZE_MB,
          );

        if (!isMountedMB) {
          return;
        }

        setAssignment(assignmentResponseMB);
        setSubmissions(submissionResponseMB.items);
        setTotalPages(submissionResponseMB.pages);
        setTotalSubmissions(submissionResponseMB.total);
        setCanGradeMB(
          permissionCodesMB.includes("submission.grade"),
        );
      } catch (requestError) {
        if (isMountedMB) {
          setError(handleApiErrorMB(requestError));
          setSubmissions([]);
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
  }, [
    assignmentId,
    normalizedAssignmentIdMB,
    page,
  ]);

  return (
    <section className="instructor-page">
      <header className="instructor-page-heading">
        <div>
          <span className="instructor-eyebrow">
            ASSESSMENT WORKSPACE
          </span>

          <h1>Assignment submissions</h1>

          <p>
            {assignment?.title ?? "Review student submissions"}
          </p>
        </div>

        {assignment && (
          <Link
            className="instructor-secondary-action"
            to={`/instructor/courses/${assignment.course_id}/assignments`}
          >
            Back to assignments
          </Link>
        )}
      </header>

      {error && (
        <div className="instructor-alert" role="alert">
          <div>
            <strong>Submissions could not be loaded.</strong>
            <p>{error}</p>
          </div>
        </div>
      )}

      {assignment && (
        <div className="instructor-list-summary">
          <div>
            <strong>{totalSubmissions}</strong>
            <span>Submissions</span>
          </div>

          <p>
            Maximum score: {assignment.max_score}
          </p>
        </div>
      )}

      {isLoading ? (
        <p>Loading submissions...</p>
      ) : submissions.length === 0 ? (
        <div className="instructor-empty-state">
          <h2>No submissions found</h2>
          <p>
            There are currently no submissions on this page.
          </p>
        </div>
      ) : (
        <div className="data-list">
          {submissions.map((submissionMB) => (
            <article
              className="data-card"
              key={submissionMB.id}
            >
              <div className="instructor-section-heading">
                <div>
                  <h2>
                    Submission #{submissionMB.id}
                  </h2>

                  <p>
                    Student #{submissionMB.student_id}
                  </p>
                </div>

                <SubmissionStatusBadgeMB
                  status={submissionMB.status}
                />
              </div>

              <dl className="details-list">
                <dt>Attempt</dt>
                <dd>{submissionMB.attempt_number}</dd>

                <dt>Submitted at</dt>
                <dd>
                  {new Date(
                    submissionMB.submitted_at,
                  ).toLocaleString()}
                </dd>

                <dt>Late</dt>
                <dd>{submissionMB.is_late ? "Yes" : "No"}</dd>

                <dt>Attachments</dt>
                <dd>
                  {submissionMB.submission_files?.length ?? 0}
                </dd>
              </dl>

              {canGradeMB ? (
                <Link
                  className="instructor-primary-action"
                  to={`/instructor/submissions/${submissionMB.id}/grade`}
                >
                  Review and grade
                </Link>
              ) : (
                <p>
                  You can view the submission list but do not have
                  the `submission.grade` permission to open the
                  grading workspace.
                </p>
              )}
            </article>
          ))}
        </div>
      )}

      <div className="pagination">
        <button
          type="button"
          disabled={isLoading || page <= 1}
          onClick={() => setPage((currentMB) => currentMB - 1)}
        >
          Previous
        </button>

        <span>
          Page {page} of {Math.max(totalPages, 1)}
        </span>

        <button
          type="button"
          disabled={
            isLoading ||
            totalPages === 0 ||
            page >= totalPages
          }
          onClick={() => setPage((currentMB) => currentMB + 1)}
        >
          Next
        </button>
      </div>
    </section>
  );
}