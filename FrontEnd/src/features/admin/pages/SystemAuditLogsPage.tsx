import { useEffect, useState, type FormEvent } from "react";

import { getAuditLogsMB } from "../api/auditApi";
import type { AuditLogMB } from "../types/adminTypes";

import TableMB from "../../../components/common/Table";
import type { TableColumnMB } from "../../../components/common/Table";

import { handleApiErrorMB } from "../../../lib/axios";

const AUDIT_PAGE_SIZE_MB = 20;

export default function SystemAuditLogsPageMB() {
  const [logs, setLogs] = useState<AuditLogMB[]>([]);

  const [action, setAction] = useState("");
  const [resourceType, setResourceType] = useState("");
  const [userIdInput, setUserIdInput] = useState("");

  const [userId, setUserId] = useState<number | undefined>();
  const [page, setPage] = useState(1);

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  async function loadAuditLogsMB(
    requestedPage = page,
    requestedUserId = userId,
    requestedAction = action,
    requestedResourceType = resourceType,
  ) {
    setIsLoading(true);
    setError("");

    try {
      const result = await getAuditLogsMB({
        limit: AUDIT_PAGE_SIZE_MB,
        offset: (requestedPage - 1) * AUDIT_PAGE_SIZE_MB,
        action: requestedAction || undefined,
        resource_type: requestedResourceType || undefined,
        user_id: requestedUserId,
      });

      setLogs(result);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
      setLogs([]);
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadAuditLogsMB(page);
  }, [page]);

  async function handleFilterMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    const normalizedUserId = userIdInput
      ? Number(userIdInput)
      : undefined;

    if (
      normalizedUserId !== undefined &&
      (!Number.isInteger(normalizedUserId) ||
        normalizedUserId <= 0)
    ) {
      setError("Enter a valid user ID.");
      return;
    }

    setUserId(normalizedUserId);
    setPage(1);

    await loadAuditLogsMB(
      1,
      normalizedUserId,
      action,
      resourceType,
    );
  }

  const columns: TableColumnMB<AuditLogMB>[] = [
    {
      key: "date",
      title: "Date",
      render: (log) => new Date(log.created_at).toLocaleString(),
    },
    {
      key: "user",
      title: "User ID",
      render: (log) => log.user_id ?? "System",
    },
    {
      key: "action",
      title: "Action",
      render: (log) => log.action,
    },
    {
      key: "resource",
      title: "Resource",
      render: (log) => log.resource_type ?? "-",
    },
    {
      key: "resourceId",
      title: "Resource ID",
      render: (log) => log.resource_id ?? "-",
    },
    {
      key: "description",
      title: "Description",
      render: (log) => log.description ?? "-",
    },
    {
      key: "ip",
      title: "IP address",
      render: (log) => log.ip_address ?? "-",
    },
  ];

  return (
    <section className="page-section">
      <h1>System Audit Logs</h1>

      {error && <p className="form-error" role="alert">{error}</p>}

      <form className="filter-bar" onSubmit={handleFilterMB}>
        <input
          type="number"
          min="1"
          step="1"
          value={userIdInput}
          onChange={(event) => setUserIdInput(event.target.value)}
          placeholder="Filter by user ID"
        />

        <input
          value={action}
          onChange={(event) => setAction(event.target.value)}
          placeholder="Filter by action"
        />

        <input
          value={resourceType}
          onChange={(event) =>
            setResourceType(event.target.value)
          }
          placeholder="Filter by resource type"
        />

        <button type="submit" disabled={isLoading}>
          Apply filters
        </button>
      </form>

      {isLoading ? (
        <p>Loading audit logs...</p>
      ) : (
        <>
          <TableMB
            columns={columns}
            data={logs}
            getRowKey={(log) => log.id}
          />

          <div className="pagination">
            <button
              type="button"
              disabled={page <= 1}
              onClick={() => setPage((current) => current - 1)}
            >
              Previous
            </button>

            <span>Page {page}</span>

            <button
              type="button"
              disabled={logs.length < AUDIT_PAGE_SIZE_MB}
              onClick={() => setPage((current) => current + 1)}
            >
              Next
            </button>
          </div>
        </>
      )}
    </section>
  );
}
