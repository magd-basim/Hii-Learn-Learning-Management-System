import { useEffect, useState } from "react";

import {
  getPermissionsMB,
  assignPermissionToRoleMB,
  removePermissionFromRoleMB,
} from "../api/permissionApi";

import {
  getRolesMB,
  isUserSuperAdminMB,
} from "../api/roleApi";

import type {
  PermissionMB,
  RoleMB,
} from "../types/adminTypes";

import { handleApiErrorMB } from "../../../lib/axios";
import { useAuthMB } from "../../auth/context/AuthContext";

function isProtectedRoleMB(role: RoleMB): boolean {
  return role.is_system || role.scope_type === "system";
}

export default function ManagePermissionsPageMB() {
  const { user, hasPermissionMB } = useAuthMB();

  const canReadRolesMB = hasPermissionMB("role.read");
  const canReadPermissionsMB = hasPermissionMB("permission.read");

  const canAssignPermissionMB =
    hasPermissionMB("permission.assign");

  const canRemovePermissionMB =
    hasPermissionMB("permission.remove");

  const [permissions, setPermissions] = useState<PermissionMB[]>([]);
  const [roles, setRoles] = useState<RoleMB[]>([]);

  const [roleId, setRoleId] = useState("");
  const [permissionId, setPermissionId] = useState("");

  const [isSuperAdminMB, setIsSuperAdminMB] = useState(false);

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const selectedRoleMB = roles.find(
    (role) => role.id === Number(roleId),
  );

  const selectedRoleIsProtectedMB = selectedRoleMB
    ? isProtectedRoleMB(selectedRoleMB)
    : false;

  const canManageSelectedRoleMB =
    Boolean(selectedRoleMB) &&
    (!selectedRoleIsProtectedMB || isSuperAdminMB);

  useEffect(() => {
    let isMountedMB = true;

    async function loadDataMB() {
      setIsLoading(true);
      setError("");

      try {
        const [
          permissionItemsMB,
          roleItemsMB,
          superAdminStatusMB,
        ] = await Promise.all([
          canReadPermissionsMB
            ? getPermissionsMB(false)
            : Promise.resolve([]),

          canReadRolesMB
            ? getRolesMB(undefined, true)
            : Promise.resolve([]),

          canReadRolesMB && user?.id
            ? isUserSuperAdminMB(user.id).catch(() => false)
            : Promise.resolve(false),
        ]);

        if (!isMountedMB) {
          return;
        }

        setPermissions(permissionItemsMB);
        setRoles(roleItemsMB);
        setIsSuperAdminMB(superAdminStatusMB);

        if (!canReadPermissionsMB) {
          setError(
            "You do not have permission to view available permissions.",
          );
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
  }, [user?.id, canReadRolesMB, canReadPermissionsMB]);

  async function handleAssignMB() {
    if (!canAssignPermissionMB) {
      setError("You do not have permission to assign permissions.");
      return;
    }

    if (!canReadRolesMB) {
      setError("You do not have permission to view roles.");
      return;
    }

    if (!selectedRoleMB || !permissionId) {
      setError("Select a role and a permission.");
      return;
    }

    if (selectedRoleIsProtectedMB && !isSuperAdminMB) {
      setError(
        "Only Super Admin can modify permissions of system roles.",
      );
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await assignPermissionToRoleMB(
        selectedRoleMB.id,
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

    if (!selectedRoleMB || !permissionId) {
      setError("Select a role and a permission.");
      return;
    }

    if (selectedRoleIsProtectedMB && !isSuperAdminMB) {
      setError(
        "Only Super Admin can modify permissions of system roles.",
      );
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await removePermissionFromRoleMB(
        selectedRoleMB.id,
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

            <label htmlFor="permission-role">Role</label>

            <select
              id="permission-role"
              value={roleId}
              onChange={(event) => setRoleId(event.target.value)}
            >
              <option value="">Select role</option>

              {roles.map((role) => {
                const protectedRoleMB = isProtectedRoleMB(role);

                return (
                  <option
                    key={role.id}
                    value={role.id}
                    disabled={protectedRoleMB && !isSuperAdminMB}
                  >
                    {role.name} ({role.scope_type})
                    {protectedRoleMB && !isSuperAdminMB
                      ? " - Super Admin only"
                      : ""}
                  </option>
                );
              })}
            </select>

            <label htmlFor="permission-item">Permission</label>

            <select
              id="permission-item"
              value={permissionId}
              onChange={(event) => setPermissionId(event.target.value)}
            >
              <option value="">Select permission</option>

              {permissions.map((permission) => (
                <option key={permission.id} value={permission.id}>
                  {permission.code}
                </option>
              ))}
            </select>

            {selectedRoleIsProtectedMB && !isSuperAdminMB && (
              <p role="status">
                This is a protected system role. Only Super Admin can
                modify its permissions.
              </p>
            )}

            <div className="form-actions">
              {canAssignPermissionMB && (
                <button
                  type="button"
                  onClick={() => void handleAssignMB()}
                  disabled={
                    isSubmitting ||
                    !canManageSelectedRoleMB ||
                    !permissionId
                  }
                >
                  Assign permission
                </button>
              )}

              {canRemovePermissionMB && (
                <button
                  type="button"
                  onClick={() => void handleRemoveMB()}
                  disabled={
                    isSubmitting ||
                    !canManageSelectedRoleMB ||
                    !permissionId
                  }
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
              Managing role permission assignments also requires the
              role.read permission.
            </p>
          </div>
        )}

      <section>
        <h2>Available permissions</h2>

        {!canReadPermissionsMB ? (
          <div className="empty-state">
            <p>Permission list access is not available.</p>
          </div>
        ) : permissions.length === 0 ? (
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