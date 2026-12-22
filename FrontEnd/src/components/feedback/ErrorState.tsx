
import IconMB from "../common/Icon";
import ButtonMB from "../common/Button";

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
      className="flex flex-col items-center rounded-2xl border border-danger/20 bg-danger-bg/40 px-5 py-8 text-center sm:px-8"
      role="alert"
      aria-live="assertive"
    >
      <div className="mb-4 grid size-14 place-items-center rounded-xl border border-danger/20 bg-danger-bg text-danger">
        <IconMB
          name="alert-circle"
          size={28}
        />
      </div>

      <h2 className="text-lg font-bold text-text-primary">
        {title}
      </h2>

      <p className="mt-2 max-w-xl break-words text-sm leading-7 text-text-secondary">
        {message}
      </p>

      {onRetry && (
        <ButtonMB
          type="button"
          variant="secondary"
          className="mt-6"
          onClick={onRetry}
          disabled={isRetrying}
          isLoading={isRetrying}
          loadingText="Retrying..."
        >
          {retryLabel}
        </ButtonMB>
      )}
    </section>
  );
}
