import { useEffect, useState } from "react";

import { getAuditLogsMB } from "../api/auditApi";
import { getAdminDashboardStatisticsMB } from "../api/adminApi";

import type {
  AuditLogMB,
  AdminDashboardStatisticsMB,
} from "../types/adminTypes";

import { handleApiErrorMB } from "../../../lib/axios";
import { useAuthMB } from "../../auth/context/AuthContext";

export default function AdminDashboardPageMB() {
  const { hasPermissionMB } = useAuthMB();

  const [statistics, setStatistics] =
    useState<AdminDashboardStatisticsMB | null>(null);

  const [recentLogs, setRecentLogs] = useState<AuditLogMB[]>([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  const canReadDashboardStatisticsMB =
  hasPermissionMB("user.read") &&
  hasPermissionMB("course.read") &&
  hasPermissionMB("enrollment.read");
  const canReadAuditLogsMB = hasPermissionMB("audit_logs.read");

  useEffect(() => {
    let isMountedMB = true;

    async function loadDashboardMB() {
      setIsLoading(true);
      setError("");

      const errorsMB: string[] = [];

      if (canReadDashboardStatisticsMB) {
        try {
          const result = await getAdminDashboardStatisticsMB();

          if (isMountedMB) {
            setStatistics(result);
          }
        } catch (requestError) {
          errorsMB.push(handleApiErrorMB(requestError));
        }
      }

      if (canReadAuditLogsMB) {
        try {
          const result = await getAuditLogsMB({
            limit: 10,
            offset: 0,
          });

          if (isMountedMB) {
            setRecentLogs(result);
          }
        } catch (requestError) {
          errorsMB.push(handleApiErrorMB(requestError));
        }
      }

      if (isMountedMB) {
        setError(errorsMB.join(" | "));
        setIsLoading(false);
      }
    }

    void loadDashboardMB();

    return () => {
      isMountedMB = false;
    };
  }, [canReadDashboardStatisticsMB, canReadAuditLogsMB]);

  return (
    <section className="page-section">
      <h1>Administrator Dashboard</h1>

      {error && (
        <p className="form-error" role="alert">
          {error}
        </p>
      )}

      {isLoading ? (
        <p>Loading dashboard...</p>
      ) : (
        <>
         {canReadDashboardStatisticsMB && statistics && (
            <>
              <h2>Platform statistics</h2>

              <div className="data-grid">
                <article className="data-card">
                  <h3>Total users</h3>
                  <p>{statistics.total_users}</p>
                </article>

                <article className="data-card">
                  <h3>Active users</h3>
                  <p>{statistics.active_users}</p>
                </article>

                <article className="data-card">
                  <h3>Total courses</h3>
                  <p>{statistics.total_courses}</p>
                </article>

                <article className="data-card">
                  <h3>Published courses</h3>
                  <p>{statistics.published_courses}</p>
                </article>

                <article className="data-card">
                  <h3>Total enrollments</h3>
                  <p>{statistics.total_enrollments}</p>
                </article>

                <article className="data-card">
                  <h3>Completed enrollments</h3>
                  <p>{statistics.completed_enrollments}</p>
                </article>
              </div>

              <h2>Recent user registrations</h2>

              {statistics.recent_users.length === 0 ? (
                <p>No recent users.</p>
              ) : (
                <div className="data-list">
                  {statistics.recent_users.map((user) => (
                    <article className="data-card" key={user.id}>
                      <strong>
                        {user.first_name} {user.last_name}
                      </strong>
                      <p>{user.email}</p>
                      <small>
                        {new Date(user.created_at).toLocaleString()}
                      </small>
                    </article>
                  ))}
                </div>
              )}

              <h2>Recent courses</h2>

              {statistics.recent_courses.length === 0 ? (
                <p>No recent courses.</p>
              ) : (
                <div className="data-list">
                  {statistics.recent_courses.map((course) => (
                    <article className="data-card" key={course.id}>
                      <strong>{course.title}</strong>
                      <p>Status: {course.status}</p>
                      <small>
                        {new Date(course.created_at).toLocaleString()}
                      </small>
                    </article>
                  ))}
                </div>
              )}

              <h2>Recent enrollments</h2>

              {statistics.recent_enrollments.length === 0 ? (
                <p>No recent enrollments.</p>
              ) : (
                <div className="data-list">
                  {statistics.recent_enrollments.map((enrollment) => (
                    <article className="data-card" key={enrollment.id}>
                      <strong>
                        Enrollment #{enrollment.id}
                      </strong>
                      <p>Course ID: {enrollment.course_id}</p>
                      <p>Student ID: {enrollment.student_id}</p>
                      <p>Status: {enrollment.status}</p>
                    </article>
                  ))}
                </div>
              )}
            </>
          )}

          {canReadAuditLogsMB && (
            <>
              <h2>Recent system activity</h2>

              {recentLogs.length === 0 ? (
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
            </>
          )}
        </>
      )}
    </section>
  );
}
