
import { useEffect, useState, type FormEvent } from "react";

import { getAdminCoursesMB } from "../api/adminApi";
import type { AdminPaginatedResponseMB } from "../types/adminTypes";
import type { CourseMB } from "../../courses/types/courseTypes";

import TableMB from "../../../components/common/Table";
import type { TableColumnMB } from "../../../components/common/Table";
import StatusBadgeMB from "../../../components/common/StatusBadge";

import { handleApiErrorMB } from "../../../lib/axios";

export default function ManageCoursesPageMB() {
  const [result, setResult] =
    useState<AdminPaginatedResponseMB<CourseMB> | null>(null);

  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");

  const [page, setPage] = useState(1);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  async function loadCoursesMB(
    requestedPage = page,
    requestedSearch = search,
    requestedStatus = statusFilter,
  ) {
    setIsLoading(true);
    setError("");

    try {
      const response = await getAdminCoursesMB({
        page: requestedPage,
        page_size: 20,
        search: requestedSearch || undefined,
        status: requestedStatus || undefined,
      });

      setResult(response);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadCoursesMB(page, search, statusFilter);
  }, [page]);

  async function handleSearchMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    setSearch(searchInput);
    setPage(1);

    await loadCoursesMB(1, searchInput, statusFilter);
  }

  async function handleStatusFilterMB(value: string) {
    setStatusFilter(value);
    setPage(1);

    await loadCoursesMB(1, search, value);
  }

  const columns: TableColumnMB<CourseMB>[] = [
    {
      key: "id",
      title: "ID",
      render: (course) => course.id,
    },
    {
      key: "title",
      title: "Course",
      render: (course) => course.title,
    },
    {
      key: "creator",
      title: "Created by",
      render: (course) => course.created_by,
    },
    {
      key: "level",
      title: "Level",
      render: (course) => course.level,
    },
    {
      key: "language",
      title: "Language",
      render: (course) => course.language,
    },
    {
      key: "visibility",
      title: "Visibility",
      render: (course) => course.visibility,
    },
    {
      key: "status",
      title: "Status",
      render: (course) => (
        <StatusBadgeMB status={course.status} />
      ),
    },
    {
      key: "created",
      title: "Created",
      render: (course) =>
        new Date(course.created_at).toLocaleDateString(),
    },
  ];

  return (
    <section className="page-section">
      <h1>Manage Courses</h1>

      {error && <p className="form-error" role="alert">{error}</p>}

      <form className="filter-bar" onSubmit={handleSearchMB}>
        <input
          value={searchInput}
          onChange={(event) => setSearchInput(event.target.value)}
          placeholder="Search course title or description"
          maxLength={100}
        />

        <select
          value={statusFilter}
          onChange={(event) =>
            void handleStatusFilterMB(event.target.value)
          }
        >
          <option value="">All statuses</option>
          <option value="draft">Draft</option>
          <option value="published">Published</option>
          <option value="archived">Archived</option>
        </select>

        <button type="submit" disabled={isLoading}>
          Search
        </button>
      </form>

      {isLoading ? (
        <p>Loading courses...</p>
      ) : result && result.items.length > 0 ? (
        <>
          <TableMB
            columns={columns}
            data={result.items}
            getRowKey={(course) => course.id}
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
        <p>No courses found.</p>
      )}
    </section>
  );
}
