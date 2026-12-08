
import { useEffect, useState, type FormEvent } from "react";

import {
  createRoleMB,
  getRolesMB,
  updateRoleMB,
} from "../api/roleApi";

import type { RoleMB } from "../types/adminTypes";

import { handleApiErrorMB } from "../../../lib/axios";
import { useAuthMB } from "../../auth/context/AuthContext";

import TableMB from "../../../components/common/Table";
import type { TableColumnMB } from "../../../components/common/Table";
import StatusBadgeMB from "../../../components/common/StatusBadge";

export default function ManageRolesPageMB() {
  const { hasPermissionMB } = useAuthMB();

  const canCreateRoleMB = hasPermissionMB("role.create");
  const canUpdateRoleMB = hasPermissionMB("role.update");

  const [roles, setRoles] = useState<RoleMB[]>([]);
  const [name, setName] = useState("");
  const [code, setCode] = useState("");
  const [description, setDescription] = useState("");

  const [scopeType, setScopeType] = useState<"system" | "course">(
    "system",
  );

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function loadRolesMB() {
    setIsLoading(true);
    setError("");

    try {
      setRoles(await getRolesMB(undefined, false));
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadRolesMB();
  }, []);

  async function handleCreateRoleMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!canCreateRoleMB) {
      setError("You do not have permission to create roles.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await createRoleMB({
        name,
        code,
        description: description || null,
        scope_type: scopeType,
      });

      setName("");
      setCode("");
      setDescription("");

      setMessage("Role created successfully.");

      await loadRolesMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleToggleRoleMB(role: RoleMB) {
    if (!canUpdateRoleMB) {
      setError("You do not have permission to update roles.");
      return;
    }

    if (role.code === "super_admin" && role.is_active) {
      setError("The super_admin role cannot be deactivated.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await updateRoleMB(role.id, {
        is_active: !role.is_active,
      });

      setMessage("Role updated successfully.");

      await loadRolesMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  const columns: TableColumnMB<RoleMB>[] = [
    {
      key: "name",
      title: "Name",
      render: (role) => role.name,
    },
    {
      key: "code",
      title: "Code",
      render: (role) => role.code,
    },
    {
      key: "scope",
      title: "Scope",
      render: (role) => role.scope_type,
    },
    {
      key: "system",
      title: "System role",
      render: (role) => role.is_system ? "Yes" : "No",
    },
    {
      key: "status",
      title: "Status",
      render: (role) => (
        <StatusBadgeMB
          status={role.is_active ? "active" : "inactive"}
        />
      ),
    },
    {
      key: "actions",
      title: "Actions",
      render: (role) => (
        canUpdateRoleMB ? (
          <button
            type="button"
            disabled={
              isSubmitting ||
              (role.code === "super_admin" && role.is_active)
            }
            onClick={() => void handleToggleRoleMB(role)}
          >
            {role.is_active ? "Deactivate" : "Activate"}
          </button>
        ) : (
          "-"
        )
      ),
    },
  ];

  return (
    <section className="page-section">
      <h1>Manage Roles</h1>

      {error && <p className="form-error">{error}</p>}
      {message && <p className="form-success">{message}</p>}

      {canCreateRoleMB && (
        <form
          className="data-form"
          onSubmit={handleCreateRoleMB}
        >
          <h2>Create role</h2>

          <label>Name</label>
          <input
            value={name}
            onChange={(event) => setName(event.target.value)}
            minLength={2}
            maxLength={100}
            required
          />

          <label>Code</label>
          <input
            value={code}
            onChange={(event) => setCode(event.target.value)}
            pattern="[a-z][a-z0-9_]*"
            minLength={2}
            maxLength={100}
            required
          />

          <label>Description</label>
          <textarea
            value={description}
            onChange={(event) => setDescription(event.target.value)}
          />

          <label>Scope</label>
          <select
            value={scopeType}
            onChange={(event) =>
              setScopeType(
                event.target.value as "system" | "course",
              )
            }
          >
            <option value="system">System</option>
            <option value="course">Course</option>
          </select>

          <button type="submit" disabled={isSubmitting}>
            Create role
          </button>
        </form>
      )}

      <h2>Existing roles</h2>

      {isLoading ? (
        <p>Loading roles...</p>
      ) : (
        <TableMB
          columns={columns}
          data={roles}
          getRowKey={(role) => role.id}
        />
      )}
    </section>
  );
}
