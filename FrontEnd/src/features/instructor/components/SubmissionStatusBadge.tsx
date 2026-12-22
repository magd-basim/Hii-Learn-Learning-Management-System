import type { SubmissionMB } from "../types/instructorTypes";

type SubmissionStatusBadgePropsMB = {
  status: SubmissionMB["status"];
};

const STATUS_LABELS_MB: Record<
  SubmissionMB["status"],
  string
> = {
  submitted: "Submitted",
  under_review: "Under review",
  graded: "Graded",
  returned: "Returned",
};

export default function SubmissionStatusBadgeMB({
  status,
}: SubmissionStatusBadgePropsMB) {
  return (
    <span
      className={`instructor-status instructor-status-${status}`}
      aria-label={`Submission status: ${STATUS_LABELS_MB[status]}`}
    >
      {STATUS_LABELS_MB[status]}
    </span>
  );
}