
import { useEffect, useState, type FormEvent } from "react";
import { Link } from "react-router-dom";

import {
  getAdminUsersMB,
  updateAdminUserStatusMB,
} from "../api/adminApi";

import type { UserMB } from "../../auth/types/authTypes";
import type { AdminPaginatedResponseMB } from "../types/adminTypes";

import TableMB from "../../../components/common/Table";
import type { TableColumnMB } from "../../../components/common/Table";
import StatusBadgeMB from "../../../components/common/StatusBadge";

import { handleApiErrorMB } from "../../../lib/axios";
import { useAuthMB } from "../../auth/context/AuthContext";

export default function ManageUsersPageMB() {
  const { hasPermissionMB } = useAuthMB();

  const canUpdateUsersMB = hasPermissionMB("user.update");

  const [result, setResult] =
    useState<AdminPaginatedResponseMB<UserMB> | null>(null);

  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<
    "all" | "active" | "inactive"
  >("all");

  const [page, setPage] = useState(1);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isUpdating, setIsUpdating] = useState(false);

  async function loadUsersMB(
    requestedPage = page,
    requestedSearch = search,
    requestedStatus = statusFilter,
  ) {
    setIsLoading(true);
    setError("");

    try {
      const response = await getAdminUsersMB({
        page: requestedPage,
        page_size: 20,
        search: requestedSearch || undefined,
        is_active:
          requestedStatus === "all"
            ? undefined
            : requestedStatus === "active",
      });

      setResult(response);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadUsersMB(page, search, statusFilter);
  }, [page]);

  async function handleSearchMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    setSearch(searchInput);
    setPage(1);

    await loadUsersMB(1, searchInput, statusFilter);
  }

  async function handleStatusFilterMB(value: string) {
    const normalizedValue = value as
      | "all"
      | "active"
      | "inactive";

    setStatusFilter(normalizedValue);
    setPage(1);

    await loadUsersMB(1, search, normalizedValue);
  }

  async function handleToggleUserStatusMB(user: UserMB) {
    if (!canUpdateUsersMB) {
      setError("You do not have permission to update users.");
      return;
    }

    const action = user.is_active ? "deactivate" : "activate";

    if (!window.confirm(`Are you sure you want to ${action} this user?`)) {
      return;
    }

    setError("");
    setMessage("");
    setIsUpdating(true);

    try {
      await updateAdminUserStatusMB(user.id, !user.is_active);

      setMessage("User status updated successfully.");
      await loadUsersMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsUpdating(false);
    }
  }

  const columns: TableColumnMB<UserMB>[] = [
    {
      key: "id",
      title: "ID",
      render: (user) => user.id,
    },
    {
      key: "name",
      title: "Name",
      render: (user) => `${user.first_name} ${user.last_name}`,
    },
    {
      key: "username",
      title: "Username",
      render: (user) => user.username,
    },
    {
      key: "email",
      title: "Email",
      render: (user) => user.email,
    },
    {
      key: "verified",
      title: "Verified",
      render: (user) => user.is_verified ? "Yes" : "No",
    },
    {
      key: "status",
      title: "Status",
      render: (user) => (
        <StatusBadgeMB
          status={user.is_active ? "active" : "inactive"}
        />
      ),
    },
    {
      key: "actions",
      title: "Actions",
      render: (user) => (
        <div className="table-actions">
          <Link to={`/admin/users/${user.id}`}>
            View details
          </Link>

          {canUpdateUsersMB && (
            <button
              type="button"
              disabled={isUpdating}
              onClick={() => void handleToggleUserStatusMB(user)}
            >
              {user.is_active ? "Deactivate" : "Activate"}
            </button>
          )}
        </div>
      ),
    },
  ];

  return (
    <section className="page-section">
      <h1>Manage Users</h1>

      {error && <p className="form-error" role="alert">{error}</p>}
      {message && <p className="form-success">{message}</p>}

      <form className="filter-bar" onSubmit={handleSearchMB}>
        <input
          value={searchInput}
          onChange={(event) => setSearchInput(event.target.value)}
          placeholder="Search name, username, or email"
          maxLength={100}
        />

        <select
          value={statusFilter}
          onChange={(event) =>
            void handleStatusFilterMB(event.target.value)
          }
        >
          <option value="all">All users</option>
          <option value="active">Active</option>
          <option value="inactive">Inactive</option>
        </select>

        <button type="submit" disabled={isLoading}>
          Search
        </button>
      </form>

      {isLoading ? (
        <p>Loading users...</p>
      ) : result && result.items.length > 0 ? (
        <>
          <TableMB
            columns={columns}
            data={result.items}
            getRowKey={(user) => user.id}
          />

          <div className="pagination">
            <button
              type="button"
              disabled={page <= 1}
              onClick={() => setPage((current) => current - 1)}
            >
              Previous
            </button>

            <span>
              Page {result.page} of {result.pages}
            </span>

            <button
              type="button"
              disabled={page >= result.pages}
              onClick={() => setPage((current) => current + 1)}
            >
              Next
            </button>
          </div>
        </>
      ) : (
        <p>No users found.</p>
      )}
    </section>
  );
}
