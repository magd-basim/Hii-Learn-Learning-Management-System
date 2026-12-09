import IconMB from "../common/Icon";

type ErrorStatePropsMB = {
  message: string;
  title?: string;
  onRetry?: () => void;
  retryLabel?: string;
  isRetrying?: boolean;
};

export default function ErrorStateMB({
  message,
  title = "Something went wrong",
  onRetry,
  retryLabel = "Try again",
  isRetrying = false,
}: ErrorStatePropsMB) {
  return (
    <section
      className="error-state"
      role="alert"
      aria-live="assertive"
    >
      <div className="feedback-icon">
        <IconMB
          name="alert-circle"
          size={28}
        />
      </div>

      <h2>{title}</h2>

      <p>{message}</p>

      {onRetry && (
        <button
          type="button"
          className="ui-button ui-button-secondary"
          onClick={onRetry}
          disabled={isRetrying}
          aria-busy={isRetrying}
        >
          {isRetrying ? "Retrying..." : retryLabel}
        </button>
      )}
    </section>
  );
}