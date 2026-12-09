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
      className="success-message"
      role="status"
      aria-live="polite"
    >
      <IconMB
        name="check-circle"
        size={20}
      />

      <p>{message}</p>
    </div>
  );
}