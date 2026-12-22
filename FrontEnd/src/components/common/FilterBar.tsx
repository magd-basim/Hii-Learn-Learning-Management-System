
import type { ReactNode } from "react";

import { RotateCcw } from "lucide-react";

import { cnMB } from "../../lib/cn";

type FilterBarPropsMB = {
  children: ReactNode;
  onReset?: () => void;
  className?: string;
  resetLabel?: string;
};

export default function FilterBarMB({
  children,
  onReset,
  className,
  resetLabel = "Reset filters",
}: FilterBarPropsMB) {
  return (
    <div
      className={cnMB(
        "flex min-w-0 flex-col gap-3 rounded-xl border border-border-subtle bg-surface p-3 sm:p-4",
        className,
      )}
    >
      <div className="flex min-w-0 flex-1 flex-wrap items-end gap-3">
        {children}
      </div>

      {onReset && (
        <div className="flex justify-end border-t border-border-subtle pt-3">
          <button
            type="button"
            onClick={onReset}
            className="inline-flex min-h-9 items-center gap-2 rounded-lg px-3 text-xs font-semibold text-text-muted transition-colors hover:bg-surface-hover hover:text-text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-border-focus"
          >
            <RotateCcw size={14} aria-hidden="true" />
            {resetLabel}
          </button>
        </div>
      )}
    </div>
  );
}
