import { useEffect, useState } from "react";
import { getPermissionsMB } from "../api/permissionApi";
import { getRolesMB } from "../api/roleApi";
import type {
  PermissionMB,
  RoleMB,
} from "../types/adminTypes";
import {
  assignPermissionToRoleMB,
  removePermissionFromRoleMB,
} from "../api/permissionApi";
import { handleApiErrorMB } from "../../../lib/axios";

export default function ManagePermissionsPageMB() {
  const [permissions, setPermissions] = useState<PermissionMB[]>([]);
  const [roles, setRoles] = useState<RoleMB[]>([]);
  const [roleId, setRoleId] = useState("");
  const [permissionId, setPermissionId] = useState("");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    async function loadDataMB() {
      try {
        const [permissionItems, roleItems] = await Promise.all([
          getPermissionsMB(false),
          getRolesMB(undefined, true),
        ]);

        setPermissions(permissionItems);
        setRoles(roleItems);
      } catch (requestError) {
        setError(handleApiErrorMB(requestError));
      }
    }

    void loadDataMB();
  }, []);

  async function handleAssignMB() {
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

  return (
    <section className="page-section">
      <h1>Manage Permissions</h1>

      {error && <p className="form-error">{error}</p>}
      {message && <p className="form-success">{message}</p>}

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
          <button
            type="button"
            onClick={handleAssignMB}
            disabled={isSubmitting}
          >
            Assign permission
          </button>

          <button
            type="button"
            onClick={handleRemoveMB}
            disabled={isSubmitting}
          >
            Remove permission
          </button>
        </div>
      </div>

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
