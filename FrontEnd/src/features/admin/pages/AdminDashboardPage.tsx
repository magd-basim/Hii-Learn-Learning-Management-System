import { useEffect, useState } from "react";
import { getAuditLogsMB } from "../api/auditApi";
import type { AuditLogMB } from "../types/adminTypes";
import { handleApiErrorMB } from "../../../lib/axios";

export default function AdminDashboardPageMB() {
  const [recentLogs, setRecentLogs] = useState<AuditLogMB[]>([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadDashboardMB() {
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
  }, []);

  return (
    <section className="page-section">
      <h1>Administrator Dashboard</h1>

      <p>
        Administrative activity available through the current API.
      </p>

      {error && <p className="form-error">{error}</p>}

      <h2>Recent system activity</h2>

      {isLoading ? (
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
