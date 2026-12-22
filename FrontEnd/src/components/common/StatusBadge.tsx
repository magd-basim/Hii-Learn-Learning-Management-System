
import { cnMB } from "../../lib/cn";

type StatusToneMB =
  | "success"
  | "warning"
  | "error"
  | "info"
  | "neutral";

type StatusBadgePropsMB = {
  status: string;
  className?: string;
};

function getStatusToneMB(
  normalizedStatusMB: string,
): StatusToneMB {
  const successStatusesMB = [
    "active",
    "published",
    "completed",
    "verified",
    "approved",
    "success",
    "passed",
  ];

  const warningStatusesMB = [
    "pending",
    "pending review",
    "suspended",
    "waiting",
  ];

  const errorStatusesMB = [
    "inactive",
    "cancelled",
    "canceled",
    "failed",
    "rejected",
    "blocked",
    "expired",
  ];

  const infoStatusesMB = [
    "processing",
    "in progress",
    "submitted",
  ];

  if (successStatusesMB.includes(normalizedStatusMB)) {
    return "success";
  }

  if (warningStatusesMB.includes(normalizedStatusMB)) {
    return "warning";
  }

  if (errorStatusesMB.includes(normalizedStatusMB)) {
    return "error";
  }

  if (infoStatusesMB.includes(normalizedStatusMB)) {
    return "info";
  }

  return "neutral";
}

const statusToneClassesMB: Record<StatusToneMB, string> = {
  success: "status-tone-success",
  warning: "status-tone-warning",
  error: "status-tone-error",
  info: "status-tone-info",
  neutral: "status-tone-neutral",
};

export default function StatusBadgeMB({
  status,
  className,
}: StatusBadgePropsMB) {
  const normalizedStatusMB = status
    .trim()
    .toLowerCase()
    .replace(/[_-]+/g, " ")
    .replace(/\s+/g, " ");

  const statusClassMB = normalizedStatusMB
    .replace(/\s+/g, "-")
    .replace(/[^a-z0-9-]/g, "");

  const statusLabelMB = normalizedStatusMB || "unknown";

  const statusToneMB = getStatusToneMB(normalizedStatusMB);

  return (
    <span
      className={cnMB(
        "status-badge inline-flex max-w-full items-center rounded-full border px-2.5 py-1 text-xs font-semibold capitalize",
        statusToneClassesMB[statusToneMB],
        `status-${statusClassMB}`,
        className,
      )}
      role="status"
      aria-label={`Status: ${statusLabelMB}`}
    >
      {statusLabelMB}
    </span>
  );
}
