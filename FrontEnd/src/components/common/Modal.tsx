import type { ReactNode } from "react";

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
  if (!isOpen) return null;

  return (
    <div className="dialog-backdrop">
      <section
        className="modal-panel"
        role="dialog"
        aria-modal="true"
        aria-label={title}
      >
        <header className="modal-header">
          <h2>{title}</h2>
          <button type="button" onClick={onClose} aria-label="Close">
            ×
          </button>
        </header>

        <div className="modal-content">
          {children}
        </div>
      </section>
    </div>
  );
}
