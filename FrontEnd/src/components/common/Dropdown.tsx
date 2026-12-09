import {
  useEffect,
  useId,
  useRef,
  useState,
  type ReactNode,
} from "react";

type DropdownPropsMB = {
  label: string;
  children: ReactNode;
};

export default function DropdownMB({
  label,
  children,
}: DropdownPropsMB) {
  const dropdownId = useId();

  const dropdownRef = useRef<HTMLDivElement | null>(
    null
  );

  const triggerRef = useRef<HTMLButtonElement | null>(
    null
  );

  const [isOpen, setIsOpen] = useState(false);

  useEffect(() => {
    if (!isOpen) {
      return;
    }

    function handleOutsideClickMB(
      event: PointerEvent
    ) {
      const target = event.target;

      if (
        target instanceof Node &&
        !dropdownRef.current?.contains(target)
      ) {
        setIsOpen(false);
      }
    }

    function handleEscapeMB(
      event: KeyboardEvent
    ) {
      if (event.key === "Escape") {
        setIsOpen(false);
        triggerRef.current?.focus();
      }
    }

    document.addEventListener(
      "pointerdown",
      handleOutsideClickMB
    );

    document.addEventListener(
      "keydown",
      handleEscapeMB
    );

    return () => {
      document.removeEventListener(
        "pointerdown",
        handleOutsideClickMB
      );

      document.removeEventListener(
        "keydown",
        handleEscapeMB
      );
    };
  }, [isOpen]);

  function toggleDropdownMB() {
    setIsOpen((current) => !current);
  }

  return (
    <div
      ref={dropdownRef}
      className="dropdown"
    >
      <button
        ref={triggerRef}
        type="button"
        aria-expanded={isOpen}
        aria-controls={dropdownId}
        aria-haspopup="true"
        onClick={toggleDropdownMB}
      >
        {label}
      </button>

      {isOpen && (
        <div
          id={dropdownId}
          className="dropdown-content"
          aria-label={`${label} options`}
        >
          {children}
        </div>
      )}
    </div>
  );
}