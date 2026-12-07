type ErrorStatePropsMB = {
  message: string;
  onRetry?: () => void;
};

export default function ErrorStateMB({
  message,
  onRetry,
}: ErrorStatePropsMB) {
  return (
    <div className="error-state" role="alert">
      <p>{message}</p>
      {onRetry && (
        <button type="button" onClick={onRetry}>
          Try again
        </button>
      )}
    </div>
  );
}
