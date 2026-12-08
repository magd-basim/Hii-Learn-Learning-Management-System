
import { useEffect, useState } from "react";

import { getAuditLogsMB } from "../api/auditApi";
import type { AuditLogMB } from "../types/adminTypes";

import { handleApiErrorMB } from "../../../lib/axios";
import { useAuthMB } from "../../auth/context/AuthContext";

export default function AdminDashboardPageMB() {
  const { hasPermissionMB } = useAuthMB();

  const [recentLogs, setRecentLogs] = useState<AuditLogMB[]>([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  const canReadAuditLogsMB =
    hasPermissionMB("audit_logs.read");

  useEffect(() => {
    let isMountedMB = true;

    async function loadDashboardMB() {
      if (!canReadAuditLogsMB) {
        setIsLoading(false);
        return;
      }

      try {
        const result = await getAuditLogsMB({
          limit: 10,
          offset: 0,
        });

        if (isMountedMB) {
          setRecentLogs(result);
        }
      } catch (requestError) {
        if (isMountedMB) {
          setError(handleApiErrorMB(requestError));
        }
      } finally {
        if (isMountedMB) {
          setIsLoading(false);
        }
      }
    }

    void loadDashboardMB();

    return () => {
      isMountedMB = false;
    };
  }, [canReadAuditLogsMB]);

  return (
    <section className="page-section">
      <h1>Administrator Dashboard</h1>

      <p>
        Administrative activity available through the current API.
      </p>

      {error && <p className="form-error">{error}</p>}

      <h2>Recent system activity</h2>

      {!canReadAuditLogsMB ? (
        <p>
          You do not have permission to view system audit logs.
        </p>
      ) : isLoading ? (
        <p>Loading activity...</p>
      ) : recentLogs.length === 0 ? (
        <p>No audit events were returned.</p>
      ) : (
        <div className="data-list">
          {recentLogs.map((log) => (
            <article className="data-card" key={log.id}>
              <strong>{log.action}</strong>

              <p>{log.description}</p>

              <small>
                {new Date(log.created_at).toLocaleString()}
              </small>
            </article>
          ))}
        </div>
      )}

      <p className="implementation-note">
        System statistics cards require backend aggregation endpoints.
      </p>
    </section>
  );
}
