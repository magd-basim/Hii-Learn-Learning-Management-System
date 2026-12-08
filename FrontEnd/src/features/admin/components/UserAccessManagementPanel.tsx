import { useEffect, useState, type FormEvent } from "react";
import { useAuthMB } from "../../auth/context/AuthContext";

import {
  assignRoleToUserMB,
  getRolesMB,
  getUserRoleAssignmentsMB,
  removeRoleAssignmentMB,
} from "../api/roleApi";

import {
  getUserEffectivePermissionsMB,
} from "../api/permissionApi";

import type {
  RoleMB,
  UserRoleAssignmentMB,
} from "../types/adminTypes";

import type {
  EffectivePermissionMB,
} from "../../auth/types/authTypes";

import { handleApiErrorMB } from "../../../lib/axios";

type UserAccessManagementPanelPropsMB = {
  userId: number;
};

export default function UserAccessManagementPanelMB({
  userId,
}: UserAccessManagementPanelPropsMB) {
  const { hasPermissionMB } = useAuthMB();

  const canReadRolesMB = hasPermissionMB("role.read");
  const canAssignRolesMB = hasPermissionMB("role.assign");
  const canReadPermissionsMB = hasPermissionMB("permission.read");

  const [roles, setRoles] = useState<RoleMB[]>([]);
  const [assignments, setAssignments] = useState<
    UserRoleAssignmentMB[]
  >([]);

  const [selectedRoleId, setSelectedRoleId] = useState("");
  const [courseIdInput, setCourseIdInput] = useState("");

  const [scopeType, setScopeType] = useState<
    "system" | "course"
  >("system");

  const [permissionCourseId, setPermissionCourseId] =
    useState("");

  const [effectivePermissions, setEffectivePermissions] =
    useState<EffectivePermissionMB[]>([]);

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isLoadingPermissions, setIsLoadingPermissions] =
    useState(false);

  const selectedRoleMB = roles.find(
    (role) => role.id === Number(selectedRoleId),
  );

  async function loadRoleDataMB() {
    if (!canReadRolesMB) {
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    setError("");

    try {
      const [roleResponse, assignmentResponse] =
        await Promise.all([
          getRolesMB(undefined, true),
          getUserRoleAssignmentsMB(userId, false),
        ]);

      setRoles(roleResponse);
      setAssignments(assignmentResponse);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadRoleDataMB();
  }, [userId, canReadRolesMB]);

  async function handleAssignRoleMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!canAssignRolesMB) {
      setError("You do not have permission to assign roles.");
      return;
    }

    if (!selectedRoleMB) {
      setError("Select a valid role.");
      return;
    }

    let normalizedCourseId: number | undefined;

    if (selectedRoleMB.scope_type === "course") {
      normalizedCourseId = Number(courseIdInput);

      if (
        !courseIdInput ||
        !Number.isInteger(normalizedCourseId) ||
        normalizedCourseId <= 0
      ) {
        setError("Enter a valid course ID for this role.");
        return;
      }
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await assignRoleToUserMB({
        user_id: userId,
        role_id: selectedRoleMB.id,
        scope_type: selectedRoleMB.scope_type,
        scope_id: normalizedCourseId ?? null,
      });

      setMessage("Role assigned successfully.");
      setSelectedRoleId("");
      setCourseIdInput("");

      await loadRoleDataMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleRemoveRoleMB(
    assignment: UserRoleAssignmentMB,
  ) {
    if (!canAssignRolesMB || !assignment.is_active) {
      return;
    }

    const role = roles.find(
      (item) => item.id === assignment.role_id,
    );

    const confirmed = window.confirm(
      `Revoke ${role?.name ?? "this role"} from this user?`,
    );

    if (!confirmed) {
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await removeRoleAssignmentMB(
        assignment.id,
        userId,
      );

      setMessage("Role assignment revoked successfully.");
      await loadRoleDataMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleLoadEffectivePermissionsMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!canReadPermissionsMB) {
      setError(
        "You do not have permission to inspect user permissions.",
      );
      return;
    }

    let normalizedCourseId: number | undefined;

    if (scopeType === "course") {
      normalizedCourseId = Number(permissionCourseId);

      if (
        !permissionCourseId ||
        !Number.isInteger(normalizedCourseId) ||
        normalizedCourseId <= 0
      ) {
        setError("Enter a valid course ID.");
        return;
      }
    }

    setError("");
    setIsLoadingPermissions(true);

    try {
      const response = await getUserEffectivePermissionsMB(
        userId,
        scopeType,
        normalizedCourseId,
      );

      setEffectivePermissions(response);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
      setEffectivePermissions([]);
    } finally {
      setIsLoadingPermissions(false);
    }
  }

  function getAssignmentStatusMB(
    assignment: UserRoleAssignmentMB,
  ) {
    if (!assignment.is_active) {
      return "Revoked";
    }

    const now = Date.now();

    if (
      assignment.starts_at &&
      new Date(assignment.starts_at).getTime() > now
    ) {
      return "Scheduled";
    }

    if (
      assignment.expires_at &&
      new Date(assignment.expires_at).getTime() <= now
    ) {
      return "Expired";
    }

    return "Active";
  }

  return (
    <section className="page-section">
      <h2>User Roles and Permissions</h2>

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

      {canReadRolesMB && (
        <>
          <h3>Role assignments</h3>

          {isLoading ? (
            <p>Loading role assignments...</p>
          ) : assignments.length === 0 ? (
            <p>No role assignments were found.</p>
          ) : (
            <div className="data-list">
              {assignments.map((assignment) => {
                const role = roles.find(
                  (item) => item.id === assignment.role_id,
                );

                return (
                  <article
                    className="data-card"
                    key={assignment.id}
                  >
                    <h4>{role?.name ?? `Role #${assignment.role_id}`}</h4>

                    <p>Role code: {role?.code ?? "-"}</p>
                    <p>Scope: {assignment.scope_type}</p>

                    {assignment.scope_type === "course" && (
                      <p>Course ID: {assignment.scope_id}</p>
                    )}

                    <p>
                      Status: {getAssignmentStatusMB(assignment)}
                    </p>

                    <p>
                      Assigned at:{" "}
                      {new Date(
                        assignment.assigned_at,
                      ).toLocaleString()}
                    </p>

                    {assignment.expires_at && (
                      <p>
                        Expires at:{" "}
                        {new Date(
                          assignment.expires_at,
                        ).toLocaleString()}
                      </p>
                    )}

                    {canAssignRolesMB &&
                      assignment.is_active && (
                        <button
                          type="button"
                          disabled={isSubmitting}
                          onClick={() =>
                            void handleRemoveRoleMB(assignment)
                          }
                        >
                          Revoke role
                        </button>
                      )}
                  </article>
                );
              })}
            </div>
          )}
        </>
      )}

      {canAssignRolesMB && canReadRolesMB && (
        <>
          <h3>Assign a role</h3>

          <form
            className="data-form"
            onSubmit={handleAssignRoleMB}
          >
            <label htmlFor="user-role-select">
              Role
            </label>

            <select
              id="user-role-select"
              value={selectedRoleId}
              onChange={(event) =>
                setSelectedRoleId(event.target.value)
              }
              required
            >
              <option value="">Select a role</option>

              {roles.map((role) => (
                <option
                  key={role.id}
                  value={role.id}
                >
                  {role.name} ({role.scope_type})
                </option>
              ))}
            </select>

            {selectedRoleMB?.scope_type === "course" && (
              <>
                <label htmlFor="role-course-id">
                  Course ID
                </label>

                <input
                  id="role-course-id"
                  type="number"
                  min="1"
                  step="1"
                  value={courseIdInput}
                  onChange={(event) =>
                    setCourseIdInput(event.target.value)
                  }
                  required
                />
              </>
            )}

            <button
              type="submit"
              disabled={isSubmitting || !selectedRoleMB}
            >
              {isSubmitting ? "Assigning..." : "Assign role"}
            </button>
          </form>
        </>
      )}

      {canReadPermissionsMB && (
        <>
          <h3>Effective permissions</h3>

          <form
            className="data-form"
            onSubmit={handleLoadEffectivePermissionsMB}
          >
            <label htmlFor="permission-scope">
              Permission scope
            </label>

            <select
              id="permission-scope"
              value={scopeType}
              onChange={(event) => {
                setScopeType(
                  event.target.value as "system" | "course",
                );
                setEffectivePermissions([]);
              }}
            >
              <option value="system">System</option>
              <option value="course">Course</option>
            </select>

            {scopeType === "course" && (
              <>
                <label htmlFor="permission-course-id">
                  Course ID
                </label>

                <input
                  id="permission-course-id"
                  type="number"
                  min="1"
                  step="1"
                  value={permissionCourseId}
                  onChange={(event) =>
                    setPermissionCourseId(event.target.value)
                  }
                  required
                />
              </>
            )}

            <button
              type="submit"
              disabled={isLoadingPermissions}
            >
              {isLoadingPermissions
                ? "Loading permissions..."
                : "View effective permissions"}
            </button>
          </form>

          {effectivePermissions.length === 0 ? (
            <p>No effective permissions loaded.</p>
          ) : (
            <div className="data-list">
              {effectivePermissions.map((permission) => (
                <article
                  className="data-card"
                  key={permission.code}
                >
                  <strong>{permission.code}</strong>
                  <p>Resource: {permission.resource}</p>
                  <p>Action: {permission.action}</p>
                </article>
              ))}
            </div>
          )}
        </>
      )}
    </section>
  );
}
