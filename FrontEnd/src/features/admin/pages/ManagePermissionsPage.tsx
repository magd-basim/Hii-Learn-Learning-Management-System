
import { useEffect, useState } from "react";

import {
  getPermissionsMB,
  assignPermissionToRoleMB,
  removePermissionFromRoleMB,
} from "../api/permissionApi";

import { getRolesMB } from "../api/roleApi";

import type {
  PermissionMB,
  RoleMB,
} from "../types/adminTypes";

import { handleApiErrorMB } from "../../../lib/axios";
import { useAuthMB } from "../../auth/context/AuthContext";

export default function ManagePermissionsPageMB() {
  const { hasPermissionMB } = useAuthMB();

  const canReadRolesMB = hasPermissionMB("role.read");
  const canAssignPermissionMB =
    hasPermissionMB("permission.assign");
  const canRemovePermissionMB =
    hasPermissionMB("permission.remove");

  const [permissions, setPermissions] = useState<PermissionMB[]>([]);
  const [roles, setRoles] = useState<RoleMB[]>([]);

  const [roleId, setRoleId] = useState("");
  const [permissionId, setPermissionId] = useState("");

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    let isMountedMB = true;

    async function loadDataMB() {
      setIsLoading(true);
      setError("");

      try {
        const [permissionItemsMB, roleItemsMB] = await Promise.all([
          getPermissionsMB(false),
          canReadRolesMB
            ? getRolesMB(undefined, true)
            : Promise.resolve([]),
        ]);

        if (isMountedMB) {
          setPermissions(permissionItemsMB);
          setRoles(roleItemsMB);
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

    void loadDataMB();

    return () => {
      isMountedMB = false;
    };
  }, [canReadRolesMB]);

  async function handleAssignMB() {
    if (!canAssignPermissionMB) {
      setError("You do not have permission to assign permissions.");
      return;
    }

    if (!canReadRolesMB) {
      setError("You do not have permission to view roles.");
      return;
    }

    if (!roleId || !permissionId) {
      setError("Select a role and a permission.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await assignPermissionToRoleMB(
        Number(roleId),
        Number(permissionId),
      );

      setMessage("Permission assigned successfully.");
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleRemoveMB() {
    if (!canRemovePermissionMB) {
      setError("You do not have permission to remove permissions.");
      return;
    }

    if (!canReadRolesMB) {
      setError("You do not have permission to view roles.");
      return;
    }

    if (!roleId || !permissionId) {
      setError("Select a role and a permission.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await removePermissionFromRoleMB(
        Number(roleId),
        Number(permissionId),
      );

      setMessage("Permission removed from role.");
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) {
    return (
      <section className="page-section">
        <h1>Manage Permissions</h1>
        <p>Loading permissions...</p>
      </section>
    );
  }

  return (
    <section className="page-section">
      <h1>Manage Permissions</h1>

      {error && (
        <p className="form-error" role="alert">
          {error}
        </p>
      )}

      {message && (
        <p className="form-success" role="status">
          {message}
        </p>
      )}

      {canReadRolesMB &&
        (canAssignPermissionMB || canRemovePermissionMB) && (
          <div className="data-form">
            <h2>Role permission assignment</h2>

            <label htmlFor="permission-role">
              Role
            </label>

            <select
              id="permission-role"
              value={roleId}
              onChange={(event) => setRoleId(event.target.value)}
            >
              <option value="">Select role</option>

              {roles.map((role) => (
                <option key={role.id} value={role.id}>
                  {role.name} ({role.scope_type})
                </option>
              ))}
            </select>

            <label htmlFor="permission-item">
              Permission
            </label>

            <select
              id="permission-item"
              value={permissionId}
              onChange={(event) =>
                setPermissionId(event.target.value)
              }
            >
              <option value="">Select permission</option>

              {permissions.map((permission) => (
                <option key={permission.id} value={permission.id}>
                  {permission.code}
                </option>
              ))}
            </select>

            <div className="form-actions">
              {canAssignPermissionMB && (
                <button
                  type="button"
                  onClick={() => void handleAssignMB()}
                  disabled={isSubmitting}
                >
                  Assign permission
                </button>
              )}

              {canRemovePermissionMB && (
                <button
                  type="button"
                  onClick={() => void handleRemoveMB()}
                  disabled={isSubmitting}
                >
                  Remove permission
                </button>
              )}
            </div>
          </div>
        )}

      {!canReadRolesMB &&
        (canAssignPermissionMB || canRemovePermissionMB) && (
          <div className="empty-state" role="status">
            <h2>Role list access is required</h2>
            <p>
              You can view available permissions, but managing role
              assignments also requires the role.read permission.
            </p>
          </div>
        )}

      <section>
        <h2>Available permissions</h2>

        {permissions.length === 0 ? (
          <div className="empty-state">
            <p>No permissions were returned.</p>
          </div>
        ) : (
          <div className="data-list">
            {permissions.map((permission) => (
              <article
                className="data-card"
                key={permission.id}
              >
                <strong>{permission.code}</strong>
                <p>
                  {permission.description ?? "No description"}
                </p>
                <small>
                  {permission.resource} · {permission.action}
                </small>
              </article>
            ))}
          </div>
        )}
      </section>
    </section>
  );
}
