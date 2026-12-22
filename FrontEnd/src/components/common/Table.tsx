
import type { ReactNode } from "react";

import { cnMB } from "../../lib/cn";

import LoadingSpinnerMB from "../feedback/LoadingSpinner";
import ErrorStateMB from "../feedback/ErrorState";

export type TableColumnMB<T> = {
  key: string;
  title: string;
  render: (item: T) => ReactNode;
};

type TablePropsMB<T> = {
  columns: TableColumnMB<T>[];
  data: T[];
  getRowKey: (item: T) => string | number;
  emptyMessage?: string;
  isLoading?: boolean;
  loadingMessage?: string;
  errorMessage?: string;
  onRetry?: () => void;
  caption?: string;
  ariaLabel?: string;
  className?: string;
};

export default function TableMB<T>({
  columns,
  data,
  getRowKey,
  emptyMessage = "No records found.",
  isLoading = false,
  loadingMessage = "Loading records...",
  errorMessage,
  onRetry,
  caption,
  ariaLabel = "Data table",
  className,
}: TablePropsMB<T>) {
  if (isLoading) {
    return (
      <div
        className="flex min-h-40 items-center justify-center rounded-xl border border-border-subtle bg-surface p-6"
        role="status"
        aria-live="polite"
      >
        <LoadingSpinnerMB label={loadingMessage} />
      </div>
    );
  }

  if (errorMessage) {
    return (
      <div className="rounded-xl border border-border-subtle bg-surface p-5">
        <ErrorStateMB
          message={errorMessage}
          onRetry={onRetry}
        />
      </div>
    );
  }

  if (data.length === 0) {
    return (
      <div
        className="flex min-h-32 items-center justify-center rounded-xl border border-dashed border-border bg-surface px-4 py-8 text-center text-sm text-text-muted"
        role="status"
      >
        {emptyMessage}
      </div>
    );
  }

  return (
    <div
      className={cnMB(
        "w-full min-w-0 overflow-x-auto rounded-xl border border-border-subtle bg-surface",
        className,
      )}
    >
      <table
        className="w-full min-w-[560px] border-collapse text-start text-sm"
        aria-label={ariaLabel}
      >
        {caption && (
          <caption className="px-4 py-3 text-start text-xs text-text-muted">
            {caption}
          </caption>
        )}

        <thead className="bg-surface-elevated">
          <tr>
            {columns.map((columnMB) => (
              <th
                key={columnMB.key}
                scope="col"
                className="whitespace-nowrap border-b border-border px-4 py-3 text-start text-xs font-semibold tracking-wide text-text-secondary"
              >
                {columnMB.title}
              </th>
            ))}
          </tr>
        </thead>

        <tbody className="divide-y divide-border-subtle">
          {data.map((itemMB) => (
            <tr
              key={getRowKey(itemMB)}
              className="transition-colors hover:bg-surface-hover/60"
            >
              {columns.map((columnMB) => (
                <td
                  key={columnMB.key}
                  className="px-4 py-3.5 align-middle text-text-secondary"
                >
                  {columnMB.render(itemMB)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
