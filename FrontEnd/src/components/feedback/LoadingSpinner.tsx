type LoadingSpinnerPropsMB = {
  label?: string;
};

export default function LoadingSpinnerMB({
  label = "Loading...",
}: LoadingSpinnerPropsMB) {
  return (
    <div className="loading-container" role="status">
      <span className="loading-spinner" aria-hidden="true" />
      <span>{label}</span>
    </div>
  );
}
