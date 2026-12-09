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

  return (
    <nav
      className="pagination"
      aria-label="Pagination"
    >
      <button
        type="button"
        aria-label="Previous page"
        disabled={page <= 1}
        onClick={() => onPageChange(page - 1)}
      >
        Previous
      </button>

      <span
        className="pagination-status"
        aria-live="polite"
        aria-atomic="true"
      >
        Page {page} of {totalPages}
      </span>

      <button
        type="button"
        aria-label="Next page"
        disabled={page >= totalPages}
        onClick={() => onPageChange(page + 1)}
      >
        Next
      </button>
    </nav>
  );
}