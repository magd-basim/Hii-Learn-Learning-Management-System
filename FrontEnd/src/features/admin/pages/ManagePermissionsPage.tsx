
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
      try {
        const [permissionItems, roleItems] = await Promise.all([
          getPermissionsMB(false),
          getRolesMB(undefined, true),
        ]);

        if (isMountedMB) {
          setPermissions(permissionItems);
          setRoles(roleItems);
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
  }, []);

  async function handleAssignMB() {
    if (!canAssignPermissionMB) {
      setError("You do not have permission to assign permissions.");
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
    return <p>Loading permissions...</p>;
  }

  return (
    <section className="page-section">
      <h1>Manage Permissions</h1>

      {error && <p className="form-error">{error}</p>}
      {message && <p className="form-success">{message}</p>}

      {(canAssignPermissionMB || canRemovePermissionMB) && (
        <div className="data-form">
          <label htmlFor="permission-role">Role</label>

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

          <label htmlFor="permission-item">Permission</label>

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

      <h2>Available permissions</h2>

      <ul>
        {permissions.map((permission) => (
          <li key={permission.id}>
            <strong>{permission.code}</strong>
            {" — "}
            {permission.description ?? "No description"}
          </li>
        ))}
      </ul>
    </section>
  );
}
