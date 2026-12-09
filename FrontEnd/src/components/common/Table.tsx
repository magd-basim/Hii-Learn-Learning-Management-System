import type { ReactNode } from "react";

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
}: TablePropsMB<T>) {
  if (isLoading) {
    return (
      <div className="table-state">
        <LoadingSpinnerMB label={loadingMessage} />
      </div>
    );
  }

  if (errorMessage) {
    return (
      <div className="table-state">
        <ErrorStateMB
          message={errorMessage}
          onRetry={onRetry}
        />
      </div>
    );
  }

  if (data.length === 0) {
    return (
      <p className="table-empty" role="status">
        {emptyMessage}
      </p>
    );
  }

  return (
    <div className="table-wrapper">
      <table
        className="data-table"
        aria-label={ariaLabel}
      >
        {caption && (
          <caption>{caption}</caption>
        )}

        <thead>
          <tr>
            {columns.map((column) => (
              <th
                key={column.key}
                scope="col"
              >
                {column.title}
              </th>
            ))}
          </tr>
        </thead>

        <tbody>
          {data.map((item) => (
            <tr key={getRowKey(item)}>
              {columns.map((column) => (
                <td key={column.key}>
                  {column.render(item)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}