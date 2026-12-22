
type LoadingSpinnerPropsMB = {
  label?: string;
  size?: "small" | "medium" | "large";
};

const spinnerSizesMB = {
  small: "size-4 border-2",
  medium: "size-5 border-[2.5px]",
  large: "size-8 border-[3px]",
};

export default function LoadingSpinnerMB({
  label = "Loading...",
  size = "medium",
}: LoadingSpinnerPropsMB) {
  return (
    <div
      className="inline-flex items-center justify-center gap-3 text-sm text-text-secondary"
      role="status"
      aria-live="polite"
      aria-atomic="true"
    >
      <span
        className={[
          "shrink-0 animate-spin rounded-full border-border border-t-brand-primary",
          spinnerSizesMB[size],
        ].join(" ")}
        aria-hidden="true"
      />

      <span>{label}</span>
    </div>
  );
}
