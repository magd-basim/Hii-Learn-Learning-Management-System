type ConfirmDialogPropsMB = {
  title: string;
  message: string;
  isOpen: boolean;
  confirmLabel?: string;
  onConfirm: () => void;
  onCancel: () => void;
  isLoading?: boolean;
};

export default function ConfirmDialogMB({
  title,
  message,
  isOpen,
  confirmLabel = "Confirm",
  onConfirm,
  onCancel,
  isLoading = false,
}: ConfirmDialogPropsMB) {
  if (!isOpen) return null;

  return (
    <div className="dialog-backdrop" role="presentation">
      <section
        className="confirm-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="confirm-dialog-title"
      >
        <h2 id="confirm-dialog-title">{title}</h2>
        <p>{message}</p>

        <div className="dialog-actions">
          <button
            type="button"
            onClick={onCancel}
            disabled={isLoading}
          >
            Cancel
          </button>

          <button
            type="button"
            onClick={onConfirm}
            disabled={isLoading}
          >
            {isLoading ? "Please wait..." : confirmLabel}
          </button>
        </div>
      </section>
    </div>
  );
}
