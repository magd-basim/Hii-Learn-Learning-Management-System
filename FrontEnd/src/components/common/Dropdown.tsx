import { useState, type ReactNode } from "react";

type DropdownPropsMB = {
  label: string;
  children: ReactNode;
};

export default function DropdownMB({
  label,
  children,
}: DropdownPropsMB) {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <div className="dropdown">
      <button
        type="button"
        aria-expanded={isOpen}
        onClick={() => setIsOpen((current) => !current)}
      >
        {label}
      </button>

      {isOpen && (
        <div className="dropdown-content">
          {children}
        </div>
      )}
    </div>
  );
}
