import { useEffect, useState } from "react";
import { getAuditLogsMB } from "../api/auditApi";
import type { AuditLogMB } from "../types/adminTypes";
import TableMB from "../../../components/common/Table";
import type { TableColumnMB } from "../../../components/common/Table";
import { handleApiErrorMB } from "../../../lib/axios";

export default function SystemAuditLogsPageMB() {
  const [logs, setLogs] = useState<AuditLogMB[]>([]);
  const [action, setAction] = useState("");
  const [resourceType, setResourceType] = useState("");
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  async function loadAuditLogsMB() {
    setIsLoading(true);
    setError("");

    try {
      const result = await getAuditLogsMB({
        limit: 100,
        offset: 0,
        action: action || undefined,
        resource_type: resourceType || undefined,
      });

      setLogs(result);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadAuditLogsMB();
  }, []);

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

      {error && <p className="form-error">{error}</p>}

      <div className="filter-bar">
        <div className="filter-controls">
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
        </div>

        <button type="button" onClick={() => void loadAuditLogsMB()}>
          Apply filters
        </button>
      </div>

      {isLoading ? (
        <p>Loading audit logs...</p>
      ) : (
        <TableMB
          columns={columns}
          data={logs}
          getRowKey={(log) => log.id}
        />
      )}
    </section>
  );
}
