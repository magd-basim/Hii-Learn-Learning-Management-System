import type { SubmissionMB } from "../types/instructorTypes";

import SubmissionFileListMB from "./SubmissionFileList";
import SubmissionStatusBadgeMB from "./SubmissionStatusBadge";

type SubmissionReviewPanelPropsMB = {
  submission: SubmissionMB;
};

export default function SubmissionReviewPanelMB({
  submission,
}: SubmissionReviewPanelPropsMB) {
  return (
    <section className="instructor-content-section">
      <div className="instructor-section-heading">
        <div>
          <h2>Submission details</h2>
          <p>
            Review the student's submitted work before grading.
          </p>
        </div>

        <SubmissionStatusBadgeMB
          status={submission.status}
        />
      </div>

      <article className="data-card">
        <dl className="details-list">
          <dt>Submission ID</dt>
          <dd>{submission.id}</dd>

          <dt>Student ID</dt>
          <dd>{submission.student_id}</dd>

          <dt>Assignment ID</dt>
          <dd>{submission.assignment_id}</dd>

          <dt>Attempt</dt>
          <dd>{submission.attempt_number}</dd>

          <dt>Submitted at</dt>
          <dd>
            {new Date(
              submission.submitted_at,
            ).toLocaleString()}
          </dd>

          <dt>Late submission</dt>
          <dd>{submission.is_late ? "Yes" : "No"}</dd>
        </dl>

        <h3>Text answer</h3>

        <div className="submission-answer">
          {submission.text_answer?.trim() ? (
            <p>{submission.text_answer}</p>
          ) : (
            <p>No text answer was submitted.</p>
          )}
        </div>
      </article>

      <SubmissionFileListMB
        submissionId={submission.id}
        files={submission.submission_files ?? []}
      />
    </section>
  );
}