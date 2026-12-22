import {
  useCallback,
  useEffect,
  useState,
  type FormEvent,
} from "react";

import {
  createRoleMB,
  getRolesMB,
  isUserSuperAdminMB,
  updateRoleMB,
} from "../api/roleApi";

import type { RoleMB } from "../types/adminTypes";

import { handleApiErrorMB } from "../../../lib/axios";
import { useAuthMB } from "../../auth/context/AuthContext";

import TableMB from "../../../components/common/Table";
import type { TableColumnMB } from "../../../components/common/Table";
import StatusBadgeMB from "../../../components/common/StatusBadge";

function isProtectedRoleMB(role: RoleMB): boolean {
  return role.is_system || role.scope_type === "system";
}

export default function ManageRolesPageMB() {
  const { user, hasPermissionMB } = useAuthMB();

  const canCreateRoleMB = hasPermissionMB("role.create");
  const canUpdateRoleMB = hasPermissionMB("role.update");

  const [roles, setRoles] = useState<RoleMB[]>([]);

  const [name, setName] = useState("");
  const [code, setCode] = useState("");
  const [description, setDescription] = useState("");

  const [scopeType, setScopeType] = useState<"system" | "course">(
    "course",
  );

  const [isSuperAdminMB, setIsSuperAdminMB] = useState(false);
  const [isAccessReadyMB, setIsAccessReadyMB] = useState(false);

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const loadRolesMB = useCallback(async () => {
    setIsLoading(true);
    setError("");

    try {
      const [roleItemsMB, superAdminStatusMB] = await Promise.all([
        getRolesMB(undefined, false),
        user?.id
          ? isUserSuperAdminMB(user.id).catch(() => false)
          : Promise.resolve(false),
      ]);

      setRoles(roleItemsMB);
      setIsSuperAdminMB(superAdminStatusMB);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
      setIsAccessReadyMB(true);
    }
  }, [user?.id]);

  useEffect(() => {
    void loadRolesMB();
  }, [loadRolesMB]);

  async function handleCreateRoleMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!canCreateRoleMB) {
      setError("You do not have permission to create roles.");
      return;
    }

    const requestedScopeMB = isSuperAdminMB
      ? scopeType
      : "course";

    if (requestedScopeMB === "system" && !isSuperAdminMB) {
      setError("Only Super Admin can create system roles.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await createRoleMB({
        name: name.trim(),
        code: code.trim(),
        description: description.trim() || null,
        scope_type: requestedScopeMB,
      });

      setName("");
      setCode("");
      setDescription("");
      setScopeType("course");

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

    if (isProtectedRoleMB(role) && !isSuperAdminMB) {
      setError("Only Super Admin can modify system roles.");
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
      render: (role) => (role.is_system ? "Yes" : "No"),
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
      render: (role) => {
        const canManageRoleMB =
          canUpdateRoleMB &&
          (!isProtectedRoleMB(role) || isSuperAdminMB);

        if (!canManageRoleMB) {
          return isProtectedRoleMB(role) ? "Super Admin only" : "-";
        }

        return (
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
        );
      },
    },
  ];

  return (
    <section className="page-section">
      <h1>Manage Roles</h1>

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

      {canCreateRoleMB && isAccessReadyMB && (
        <form
          className="data-form"
          onSubmit={handleCreateRoleMB}
        >
          <h2>Create role</h2>

          <label htmlFor="role-name">Name</label>
          <input
            id="role-name"
            value={name}
            onChange={(event) => setName(event.target.value)}
            minLength={2}
            maxLength={100}
            required
          />

          <label htmlFor="role-code">Code</label>
          <input
            id="role-code"
            value={code}
            onChange={(event) => setCode(event.target.value)}
            pattern="[a-z][a-z0-9_]*"
            minLength={2}
            maxLength={100}
            required
          />

          <label htmlFor="role-description">Description</label>
          <textarea
            id="role-description"
            value={description}
            onChange={(event) => setDescription(event.target.value)}
          />

          {isSuperAdminMB ? (
            <>
              <label htmlFor="role-scope">Scope</label>
              <select
                id="role-scope"
                value={scopeType}
                onChange={(event) =>
                  setScopeType(
                    event.target.value as "system" | "course",
                  )
                }
              >
                <option value="course">Course</option>
                <option value="system">System</option>
              </select>
            </>
          ) : (
            <p>
              Scope: Course. System roles can only be created by Super
              Admin.
            </p>
          )}

          <button
            type="submit"
            disabled={isSubmitting || !isAccessReadyMB}
          >
            {isSubmitting ? "Creating..." : "Create role"}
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