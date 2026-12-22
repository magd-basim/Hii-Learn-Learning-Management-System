import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import {
  getAdminUserDetailsMB,
  getAdminUserSessionsMB,
} from "../api/adminApi";

import { getUserAuditLogsMB } from "../api/auditApi";

import UserAccessManagementPanelMB from "../components/UserAccessManagementPanel";

import type {
  UserMB,
  SessionMB,
} from "../../auth/types/authTypes";

import type {
  AuditLogMB,
} from "../types/adminTypes";

import { handleApiErrorMB } from "../../../lib/axios";
import { useAuthMB } from "../../auth/context/AuthContext";

export default function AdminUserDetailsPageMB() {
  const { userId } = useParams<{ userId: string }>();

  const { hasPermissionMB } = useAuthMB();

  const canReadAuditLogsMB =
    hasPermissionMB("audit_logs.read");

  const canReadRolesMB =
    hasPermissionMB("role.read");

  const canAssignRolesMB =
    hasPermissionMB("role.assign");

  const canReadPermissionsMB =
    hasPermissionMB("permission.read");

  const canManageUserAccessMB =
    canReadRolesMB ||
    canAssignRolesMB ||
    canReadPermissionsMB;

  const [user, setUser] = useState<UserMB | null>(null);

  const [sessions, setSessions] = useState<SessionMB[]>([]);

  const [auditLogs, setAuditLogs] = useState<AuditLogMB[]>([]);

  const [error, setError] = useState("");

  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadUserDetailsMB() {
      const normalizedUserIdMB = Number(userId);

      setUser(null);
      setSessions([]);
      setAuditLogs([]);
      setError("");

      if (
        !userId ||
        !Number.isInteger(normalizedUserIdMB) ||
        normalizedUserIdMB <= 0
      ) {
        setError("Invalid user ID.");
        setIsLoading(false);
        return;
      }

      setIsLoading(true);

      const errorsMB: string[] = [];

      try {
        const userResponseMB =
          await getAdminUserDetailsMB(normalizedUserIdMB);

        if (!isMountedMB) {
          return;
        }

        setUser(userResponseMB);
      } catch (requestError) {
        errorsMB.push(handleApiErrorMB(requestError));

        if (isMountedMB) {
          setError(errorsMB.join(" | "));
          setIsLoading(false);
        }

        return;
      }

      const sessionTaskMB = getAdminUserSessionsMB(
        normalizedUserIdMB,
      )
        .then((responseMB) => {
          if (isMountedMB) {
            setSessions(responseMB);
          }
        })
        .catch((requestError) => {
          errorsMB.push(handleApiErrorMB(requestError));
        });

      const auditTaskMB = canReadAuditLogsMB
        ? getUserAuditLogsMB(normalizedUserIdMB, 20, 0)
            .then((responseMB) => {
              if (isMountedMB) {
                setAuditLogs(responseMB);
              }
            })
            .catch((requestError) => {
              errorsMB.push(handleApiErrorMB(requestError));
            })
        : Promise.resolve();

      await Promise.all([
        sessionTaskMB,
        auditTaskMB,
      ]);

      if (isMountedMB) {
        setError(errorsMB.join(" | "));
        setIsLoading(false);
      }
    }

    void loadUserDetailsMB();

    return () => {
      isMountedMB = false;
    };
  }, [
    userId,
    canReadAuditLogsMB,
  ]);

  if (isLoading) {
    return (
      <section className="page-section">
        <Link to="/admin/users">Back to users</Link>
        <h1>User Details</h1>
        <p>Loading user details...</p>
      </section>
    );
  }

  if (!user) {
    return (
      <section className="page-section">
        <Link to="/admin/users">Back to users</Link>

        <h1>User Details</h1>

        <p className="form-error" role="alert">
          {error || "User not found."}
        </p>
      </section>
    );
  }

  return (
    <section className="page-section">
      <Link to="/admin/users">Back to users</Link>

      <h1>User Details</h1>

      {error && (
        <p className="form-error" role="alert">
          {error}
        </p>
      )}

      <article className="data-card">
        <h2>
          {user.first_name} {user.last_name}
        </h2>

        <dl className="details-list">
          <dt>User ID</dt>
          <dd>{user.id}</dd>

          <dt>Username</dt>
          <dd>{user.username}</dd>

          <dt>Email</dt>
          <dd>{user.email}</dd>

          <dt>Account status</dt>
          <dd>{user.is_active ? "Active" : "Inactive"}</dd>

          <dt>Email verification</dt>
          <dd>{user.is_verified ? "Verified" : "Not verified"}</dd>

          <dt>Registration date</dt>
          <dd>
            {new Date(user.created_at).toLocaleString()}
          </dd>
        </dl>
      </article>

      {canManageUserAccessMB && (
        <UserAccessManagementPanelMB
          userId={user.id}
        />
      )}

      <section>
        <h2>Active Sessions</h2>

        {sessions.length === 0 ? (
          <p>No active sessions were returned.</p>
        ) : (
          <div className="data-list">
            {sessions.map((session) => (
              <article
                className="data-card"
                key={session.session_key}
              >
                <p>
                  Device: {session.device_name ?? "Unknown"}
                </p>

                <p>
                  Type: {session.device_type ?? "Unknown"}
                </p>

                <p>
                  IP: {session.ip_address ?? "Unknown"}
                </p>

                <p>
                  Last activity:{" "}
                  {new Date(
                    session.last_activity_at,
                  ).toLocaleString()}
                </p>

                <p>
                  Expires:{" "}
                  {new Date(
                    session.expires_at,
                  ).toLocaleString()}
                </p>
              </article>
            ))}
          </div>
        )}
      </section>

      {canReadAuditLogsMB && (
        <section>
          <h2>User Audit Activity</h2>

          {auditLogs.length === 0 ? (
            <p>No audit activity was returned.</p>
          ) : (
            <div className="data-list">
              {auditLogs.map((log) => (
                <article
                  className="data-card"
                  key={log.id}
                >
                  <strong>{log.action}</strong>

                  <p>{log.description ?? "-"}</p>

                  <p>
                    Resource: {log.resource_type ?? "-"}
                  </p>

                  <p>
                    Resource ID: {log.resource_id ?? "-"}
                  </p>

                  <small>
                    {new Date(
                      log.created_at,
                    ).toLocaleString()}
                  </small>
                </article>
              ))}
            </div>
          )}
        </section>
      )}
    </section>
  );
}