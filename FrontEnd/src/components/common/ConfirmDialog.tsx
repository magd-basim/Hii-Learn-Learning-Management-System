import {
  useEffect,
  useId,
  useRef,
} from "react";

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
  const titleId = useId();
  const messageId = useId();

  const dialogRef = useRef<HTMLElement | null>(null);

  useEffect(() => {
    if (!isOpen) {
      return;
    }

    const dialogElement = dialogRef.current;

    if (!dialogElement) {
      return;
    }

    const previousActiveElement =
      document.activeElement instanceof HTMLElement
        ? document.activeElement
        : null;

    const previousOverflow = document.body.style.overflow;

    document.body.style.overflow = "hidden";

    const focusableSelector = [
      "button:not([disabled])",
      "a[href]",
      "input:not([disabled])",
      "select:not([disabled])",
      "textarea:not([disabled])",
      "[tabindex]:not([tabindex='-1'])",
    ].join(",");

    const getFocusableElementsMB = () => {
      return Array.from(
        dialogElement.querySelectorAll<HTMLElement>(
          focusableSelector
        )
      );
    };

    const initialFocusableElement =
      getFocusableElementsMB()[0];

    if (initialFocusableElement) {
      initialFocusableElement.focus();
    } else {
      dialogElement.focus();
    }

    const handleDialogKeyboardMB = (
      event: KeyboardEvent
    ) => {
      if (event.key === "Escape") {
        event.preventDefault();

        if (!isLoading) {
          onCancel();
        }

        return;
      }

      if (event.key !== "Tab") {
        return;
      }

      const focusableElements =
        getFocusableElementsMB();

      if (focusableElements.length === 0) {
        event.preventDefault();
        dialogElement.focus();
        return;
      }

      const firstElement = focusableElements[0];

      const lastElement =
        focusableElements[
          focusableElements.length - 1
        ];

      const activeElement = document.activeElement;

      if (
        event.shiftKey &&
        (
          activeElement === firstElement ||
          activeElement === dialogElement
        )
      ) {
        event.preventDefault();
        lastElement.focus();
        return;
      }

      if (
        !event.shiftKey &&
        (
          activeElement === lastElement ||
          activeElement === dialogElement
        )
      ) {
        event.preventDefault();
        firstElement.focus();
      }
    };

    document.addEventListener(
      "keydown",
      handleDialogKeyboardMB
    );

    return () => {
      document.removeEventListener(
        "keydown",
        handleDialogKeyboardMB
      );

      document.body.style.overflow =
        previousOverflow;

      if (previousActiveElement?.isConnected) {
        previousActiveElement.focus();
      }
    };
  }, [isOpen, isLoading, onCancel]);

  if (!isOpen) {
    return null;
  }

  return (
    <div
      className="dialog-backdrop"
      role="presentation"
    >
      <section
        ref={dialogRef}
        className="confirm-dialog"
        role="alertdialog"
        aria-modal="true"
        aria-labelledby={titleId}
        aria-describedby={messageId}
        tabIndex={-1}
      >
        <h2 id={titleId}>
          {title}
        </h2>

        <p id={messageId}>
          {message}
        </p>

        <div className="dialog-actions">
          <button
            type="button"
            className="ui-button ui-button-secondary"
            onClick={onCancel}
            disabled={isLoading}
          >
            Cancel
          </button>

          <button
            type="button"
            className="ui-button ui-button-danger"
            onClick={onConfirm}
            disabled={isLoading}
            aria-busy={isLoading}
          >
            {isLoading
              ? "Please wait..."
              : confirmLabel}
          </button>
        </div>
      </section>
    </div>
  );
}