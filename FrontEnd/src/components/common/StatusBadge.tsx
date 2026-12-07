type StatusBadgePropsMB = {
  status: string;
};

export default function StatusBadgeMB({
  status,
}: StatusBadgePropsMB) {
  const normalizedStatus = status.toLowerCase().replaceAll("_", " ");

  return (
    <span
      className={`status-badge status-${status
        .toLowerCase()
        .replaceAll("_", "-")}`}
    >
      {normalizedStatus}
    </span>
  );
}
