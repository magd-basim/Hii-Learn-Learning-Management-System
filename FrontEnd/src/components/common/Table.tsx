import type { ReactNode } from "react";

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
};

export default function TableMB<T>({
  columns,
  data,
  getRowKey,
  emptyMessage = "No records found.",
}: TablePropsMB<T>) {
  if (data.length === 0) {
    return <p className="table-empty">{emptyMessage}</p>;
  }

  return (
    <div className="table-wrapper">
      <table className="data-table">
        <thead>
          <tr>
            {columns.map((column) => (
              <th key={column.key} scope="col">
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
