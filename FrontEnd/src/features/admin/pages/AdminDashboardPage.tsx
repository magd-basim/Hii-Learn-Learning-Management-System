import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { getAuditLogsMB } from "../api/auditApi";
import { getAdminDashboardStatisticsMB } from "../api/adminApi";
import { isUserSuperAdminMB } from "../api/roleApi";

import type {
  AuditLogMB,
  AdminDashboardStatisticsMB,
} from "../types/adminTypes";

import { handleApiErrorMB } from "../../../lib/axios";
import { useAuthMB } from "../../auth/context/AuthContext";

type DashboardLinkMB = {
  label: string;
  path: string;
  permission: string;
};

const DASHBOARD_LINKS_MB: DashboardLinkMB[] = [
  {
    label: "Manage users",
    path: "/admin/users",
    permission: "user.read",
  },
  {
    label: "Manage roles",
    path: "/admin/roles",
    permission: "role.read",
  },
  {
    label: "Manage permissions",
    path: "/admin/permissions",
    permission: "permission.read",
  },
  {
    label: "Manage courses",
    path: "/admin/courses",
    permission: "course.read",
  },
  {
    label: "Manage enrollments",
    path: "/admin/enrollments",
    permission: "enrollment.read",
  },
  {
    label: "Audit logs",
    path: "/admin/audit-logs",
    permission: "audit_logs.read",
  },
];

export default function AdminDashboardPageMB() {
  const { user, hasPermissionMB } = useAuthMB();

  const canReadDashboardStatisticsMB =
    hasPermissionMB("user.read") &&
    hasPermissionMB("course.read") &&
    hasPermissionMB("enrollment.read");

  const canReadAuditLogsMB =
    hasPermissionMB("audit_logs.read");

  const canReadRolesMB =
    hasPermissionMB("role.read");

  const [statistics, setStatistics] =
    useState<AdminDashboardStatisticsMB | null>(null);

  const [recentLogs, setRecentLogs] =
    useState<AuditLogMB[]>([]);

  const [isSuperAdminMB, setIsSuperAdminMB] =
    useState(false);

  const [error, setError] = useState("");

  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadDashboardMB() {
      setIsLoading(true);
      setError("");

      const errorsMB: string[] = [];

      const tasksMB: Promise<void>[] = [];

      if (canReadDashboardStatisticsMB) {
        tasksMB.push(
          getAdminDashboardStatisticsMB()
            .then((resultMB) => {
              if (isMountedMB) {
                setStatistics(resultMB);
              }
            })
            .catch((requestError) => {
              errorsMB.push(handleApiErrorMB(requestError));
            }),
        );
      } else {
        setStatistics(null);
      }

      if (canReadAuditLogsMB) {
        tasksMB.push(
          getAuditLogsMB({
            limit: 10,
            offset: 0,
          })
            .then((resultMB) => {
              if (isMountedMB) {
                setRecentLogs(resultMB);
              }
            })
            .catch((requestError) => {
              errorsMB.push(handleApiErrorMB(requestError));
            }),
        );
      } else {
        setRecentLogs([]);
      }

      if (canReadRolesMB && user?.id) {
        tasksMB.push(
          isUserSuperAdminMB(user.id)
            .then((resultMB) => {
              if (isMountedMB) {
                setIsSuperAdminMB(resultMB);
              }
            })
            .catch(() => {
              if (isMountedMB) {
                setIsSuperAdminMB(false);
              }
            }),
        );
      } else {
        setIsSuperAdminMB(false);
      }

      await Promise.all(tasksMB);

      if (isMountedMB) {
        setError(errorsMB.join(" | "));
        setIsLoading(false);
      }
    }

    void loadDashboardMB();

    return () => {
      isMountedMB = false;
    };
  }, [
    user?.id,
    canReadDashboardStatisticsMB,
    canReadAuditLogsMB,
    canReadRolesMB,
  ]);

  const visibleDashboardLinksMB = DASHBOARD_LINKS_MB.filter(
    (item) => hasPermissionMB(item.permission),
  );

  return (
    <section className="page-section">
      <header>
        <p>
          {isSuperAdminMB
            ? "SUPER ADMIN WORKSPACE"
            : "ADMINISTRATION WORKSPACE"}
        </p>

        <h1>
          {isSuperAdminMB
            ? "Super Admin Dashboard"
            : "Administrator Dashboard"}
        </h1>

        <p>
          {isSuperAdminMB
            ? "Manage system-level access and oversee platform operations."
            : "Manage the platform resources available to your administrative role."}
        </p>
      </header>

      {error && (
        <p className="form-error" role="alert">
          {error}
        </p>
      )}

      {isLoading ? (
        <p>Loading dashboard...</p>
      ) : (
        <>
          <section>
            <h2>Quick access</h2>

            {visibleDashboardLinksMB.length === 0 ? (
              <p>
                No administrative sections are available for your
                current permissions.
              </p>
            ) : (
              <div className="data-grid">
                {visibleDashboardLinksMB.map((item) => (
                  <article
                    className="data-card"
                    key={item.path}
                  >
                    <h3>{item.label}</h3>

                    <Link to={item.path}>
                      Open section
                    </Link>
                  </article>
                ))}
              </div>
            )}
          </section>

          <section>
            <h2>Platform statistics</h2>

            {!canReadDashboardStatisticsMB ? (
              <p>
                The statistics endpoint requires all of these
                permissions: user.read, course.read, and
                enrollment.read.
              </p>
            ) : statistics ? (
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
            ) : (
              <p>Platform statistics are currently unavailable.</p>
            )}
          </section>

          {statistics && canReadDashboardStatisticsMB && (
            <>
              <section>
                <h2>Recent user registrations</h2>

                {statistics.recent_users.length === 0 ? (
                  <p>No recent users.</p>
                ) : (
                  <div className="data-list">
                    {statistics.recent_users.map((registeredUserMB) => (
                      <article
                        className="data-card"
                        key={registeredUserMB.id}
                      >
                        <strong>
                          {registeredUserMB.first_name}{" "}
                          {registeredUserMB.last_name}
                        </strong>

                        <p>{registeredUserMB.email}</p>

                        <small>
                          {new Date(
                            registeredUserMB.created_at,
                          ).toLocaleString()}
                        </small>

                        {hasPermissionMB("user.read") && (
                          <Link
                            to={`/admin/users/${registeredUserMB.id}`}
                          >
                            View user
                          </Link>
                        )}
                      </article>
                    ))}
                  </div>
                )}
              </section>

              <section>
                <h2>Recent courses</h2>

                {statistics.recent_courses.length === 0 ? (
                  <p>No recent courses.</p>
                ) : (
                  <div className="data-list">
                    {statistics.recent_courses.map((courseMB) => (
                      <article
                        className="data-card"
                        key={courseMB.id}
                      >
                        <strong>{courseMB.title}</strong>

                        <p>Status: {courseMB.status}</p>

                        <small>
                          {new Date(
                            courseMB.created_at,
                          ).toLocaleString()}
                        </small>
                      </article>
                    ))}
                  </div>
                )}
              </section>

              <section>
                <h2>Recent enrollments</h2>

                {statistics.recent_enrollments.length === 0 ? (
                  <p>No recent enrollments.</p>
                ) : (
                  <div className="data-list">
                    {statistics.recent_enrollments.map(
                      (enrollmentMB) => (
                        <article
                          className="data-card"
                          key={enrollmentMB.id}
                        >
                          <strong>
                            Enrollment #{enrollmentMB.id}
                          </strong>

                          <p>
                            Course ID: {enrollmentMB.course_id}
                          </p>

                          <p>
                            Student ID: {enrollmentMB.student_id}
                          </p>

                          <p>Status: {enrollmentMB.status}</p>
                        </article>
                      ),
                    )}
                  </div>
                )}
              </section>
            </>
          )}

          {canReadAuditLogsMB && (
            <section>
              <h2>Recent system activity</h2>

              {recentLogs.length === 0 ? (
                <p>No audit events were returned.</p>
              ) : (
                <div className="data-list">
                  {recentLogs.map((logMB) => (
                    <article
                      className="data-card"
                      key={logMB.id}
                    >
                      <strong>{logMB.action}</strong>

                      <p>{logMB.description ?? "-"}</p>

                      <p>
                        Resource: {logMB.resource_type ?? "-"}
                      </p>

                      <small>
                        {new Date(
                          logMB.created_at,
                        ).toLocaleString()}
                      </small>
                    </article>
                  ))}
                </div>
              )}

              <Link to="/admin/audit-logs">
                View all audit logs
              </Link>
            </section>
          )}
        </>
      )}
    </section>
  );
}