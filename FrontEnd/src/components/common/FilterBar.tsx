import type { ReactNode } from "react";

type FilterBarPropsMB = {
  children: ReactNode;
  onReset?: () => void;
};

export default function FilterBarMB({
  children,
  onReset,
}: FilterBarPropsMB) {
  return (
    <div className="filter-bar">
      <div className="filter-controls">
        {children}
      </div>

      {onReset && (
        <button type="button" onClick={onReset}>
          Reset filters
        </button>
      )}
    </div>
  );
}
