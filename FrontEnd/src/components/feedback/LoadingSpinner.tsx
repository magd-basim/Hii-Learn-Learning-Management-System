type LoadingSpinnerPropsMB = {
  label?: string;
  size?: "small" | "medium" | "large";
};

export default function LoadingSpinnerMB({
  label = "Loading...",
  size = "medium",
}: LoadingSpinnerPropsMB) {
  return (
    <div
      className={`loading-container loading-${size}`}
      role="status"
      aria-live="polite"
      aria-atomic="true"
    >
      <span
        className="loading-spinner"
        aria-hidden="true"
      />

      <span>{label}</span>
    </div>
  );
}