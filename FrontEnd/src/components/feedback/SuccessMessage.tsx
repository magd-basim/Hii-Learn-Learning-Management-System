
import IconMB from "../common/Icon";

type SuccessMessagePropsMB = {
  message?: string;
};

export default function SuccessMessageMB({
  message,
}: SuccessMessagePropsMB) {
  if (!message) {
    return null;
  }

  return (
    <div
      className="flex items-start gap-3 rounded-xl border border-success/20 bg-success-bg/60 px-4 py-3 text-success"
      role="status"
      aria-live="polite"
    >
      <IconMB
        name="check-circle"
        size={20}
        className="mt-0.5 shrink-0"
      />

      <p className="min-w-0 text-sm leading-6 text-text-primary">
        {message}
      </p>
    </div>
  );
}
