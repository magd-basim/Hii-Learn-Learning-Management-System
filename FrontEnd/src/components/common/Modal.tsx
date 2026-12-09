import {
  useEffect,
  useId,
  useRef,
  type ReactNode,
} from "react";

type ModalPropsMB = {
  title: string;
  isOpen: boolean;
  onClose: () => void;
  children: ReactNode;
};

export default function ModalMB({
  title,
  isOpen,
  onClose,
  children,
}: ModalPropsMB) {
  const titleId = useId();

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
      "a[href]",
      "button:not([disabled])",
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
        onClose();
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
  }, [isOpen, onClose]);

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
        className="modal-panel"
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        tabIndex={-1}
      >
        <header className="modal-header">
          <h2 id={titleId}>
            {title}
          </h2>

          <button
            type="button"
            onClick={onClose}
            aria-label="Close dialog"
          >
            Close
          </button>
        </header>

        <div className="modal-content">
          {children}
        </div>
      </section>
    </div>
  );
}