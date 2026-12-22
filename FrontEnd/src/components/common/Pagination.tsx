
import {
  ChevronLeft,
  ChevronRight,
} from "lucide-react";

type PaginationPropsMB = {
  page: number;
  totalPages: number;
  onPageChange: (page: number) => void;
};

export default function PaginationMB({
  page,
  totalPages,
  onPageChange,
}: PaginationPropsMB) {
  if (totalPages <= 1) {
    return null;
  }

  const currentPageMB = Math.min(
    Math.max(page, 1),
    totalPages,
  );

  return (
    <nav
      className="flex flex-wrap items-center justify-between gap-3 border-t border-border-subtle pt-4"
      aria-label="Pagination"
    >
      <button
        type="button"
        aria-label="Previous page"
        disabled={currentPageMB <= 1}
        onClick={() => onPageChange(currentPageMB - 1)}
        className="inline-flex min-h-9 items-center gap-2 rounded-lg border border-border bg-surface px-3 text-sm font-medium text-text-secondary transition-colors hover:bg-surface-hover hover:text-text-primary disabled:pointer-events-none disabled:opacity-40"
      >
        <ChevronLeft size={16} aria-hidden="true" />
        <span>Previous</span>
      </button>

      <span
        className="text-sm text-text-muted"
        aria-live="polite"
        aria-atomic="true"
      >
        Page{" "}
        <strong className="font-semibold text-text-primary">
          {currentPageMB}
        </strong>{" "}
        of {totalPages}
      </span>

      <button
        type="button"
        aria-label="Next page"
        disabled={currentPageMB >= totalPages}
        onClick={() => onPageChange(currentPageMB + 1)}
        className="inline-flex min-h-9 items-center gap-2 rounded-lg border border-border bg-surface px-3 text-sm font-medium text-text-secondary transition-colors hover:bg-surface-hover hover:text-text-primary disabled:pointer-events-none disabled:opacity-40"
      >
        <span>Next</span>
        <ChevronRight size={16} aria-hidden="true" />
      </button>
    </nav>
  );
}
