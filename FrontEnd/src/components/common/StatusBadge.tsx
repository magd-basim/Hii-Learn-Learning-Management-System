type StatusToneMB =
  | "success"
  | "warning"
  | "error"
  | "info"
  | "neutral";

type StatusBadgePropsMB = {
  status: string;
};

function getStatusToneMB(
  normalizedStatus: string
): StatusToneMB {
  const successStatuses = [
    "active",
    "published",
    "completed",
    "verified",
    "approved",
    "success",
    "passed",
  ];

  const warningStatuses = [
    "pending",
    "pending review",
    "suspended",
    "waiting",
  ];

  const errorStatuses = [
    "inactive",
    "cancelled",
    "canceled",
    "failed",
    "rejected",
    "blocked",
    "expired",
  ];

  const infoStatuses = [
    "processing",
    "in progress",
    "submitted",
  ];

  if (successStatuses.includes(normalizedStatus)) {
    return "success";
  }

  if (warningStatuses.includes(normalizedStatus)) {
    return "warning";
  }

  if (errorStatuses.includes(normalizedStatus)) {
    return "error";
  }

  if (infoStatuses.includes(normalizedStatus)) {
    return "info";
  }

  return "neutral";
}

export default function StatusBadgeMB({
  status,
}: StatusBadgePropsMB) {
  const normalizedStatus = status
    .trim()
    .toLowerCase()
    .replace(/[_-]+/g, " ")
    .replace(/\s+/g, " ");

  const statusClass = normalizedStatus
    .replace(/\s+/g, "-")
    .replace(/[^a-z0-9-]/g, "");

  const statusLabel =
    normalizedStatus || "unknown";

  const statusTone =
    getStatusToneMB(normalizedStatus);

  return (
    <span
      className={[
        "status-badge",
        `status-${statusClass}`,
        `status-tone-${statusTone}`,
      ].join(" ")}
      role="status"
      aria-label={`Status: ${statusLabel}`}
    >
      {statusLabel}
    </span>
  );
}