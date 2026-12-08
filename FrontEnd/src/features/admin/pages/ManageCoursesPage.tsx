
import { useEffect, useState, type FormEvent } from "react";

import {
  archiveAdminCourseMB,
  assignAdminCourseInstructorMB,
  getAdminCourseInstructorsMB,
  getAdminCoursesMB,
  publishAdminCourseMB,
  removeAdminCourseInstructorMB,
  unpublishAdminCourseMB,
} from "../api/adminApi";

import type {
  AdminPaginatedResponseMB,
  CourseInstructorMB,
} from "../types/adminTypes";

import type { CourseMB } from "../../courses/types/courseTypes";

import TableMB from "../../../components/common/Table";
import type { TableColumnMB } from "../../../components/common/Table";
import StatusBadgeMB from "../../../components/common/StatusBadge";

import { handleApiErrorMB } from "../../../lib/axios";
import { useAuthMB } from "../../auth/context/AuthContext";

export default function ManageCoursesPageMB() {
  const { hasPermissionMB } = useAuthMB();

  const canPublishCoursesMB = hasPermissionMB("course.publish");
  const canArchiveCoursesMB = hasPermissionMB("course.archive");
  const canAssignInstructorsMB =
    hasPermissionMB("course.assign_instructor");

  const [result, setResult] =
    useState<AdminPaginatedResponseMB<CourseMB> | null>(null);

  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");

  const [page, setPage] = useState(1);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const [selectedCourseId, setSelectedCourseId] = useState("");
  const [instructorUserId, setInstructorUserId] = useState("");
  const [instructorRole, setInstructorRole] = useState<
    "instructor" | "assistant_instructor"
  >("instructor");

  const [instructors, setInstructors] = useState<CourseInstructorMB[]>([]);
  const [isLoadingInstructors, setIsLoadingInstructors] = useState(false);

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

      if (
        selectedCourseId &&
        !response.items.some(
          (course) => course.id === Number(selectedCourseId),
        )
      ) {
        setSelectedCourseId("");
        setInstructors([]);
      }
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

  async function handleCourseStatusMB(
    course: CourseMB,
    action: "publish" | "unpublish" | "archive",
  ) {
    const confirmed = window.confirm(
      `Are you sure you want to ${action} course "${course.title}"?`,
    );

    if (!confirmed) return;

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      if (action === "publish") {
        await publishAdminCourseMB(course.id);
      } else if (action === "unpublish") {
        await unpublishAdminCourseMB(course.id);
      } else {
        await archiveAdminCourseMB(course.id);
      }

      setMessage("Course status updated successfully.");
      await loadCoursesMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function loadCourseInstructorsMB(courseId: number) {
    setIsLoadingInstructors(true);
    setError("");
    setInstructors([]);

    try {
      const response =
        await getAdminCourseInstructorsMB(courseId);

      setInstructors(response);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoadingInstructors(false);
    }
  }

  async function handleSelectCourseMB(value: string) {
    setSelectedCourseId(value);
    setInstructors([]);

    if (value) {
      await loadCourseInstructorsMB(Number(value));
    }
  }

  async function handleAssignInstructorMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    const normalizedUserId = Number(instructorUserId);
    const normalizedCourseId = Number(selectedCourseId);

    if (
      !Number.isInteger(normalizedCourseId) ||
      normalizedCourseId <= 0 ||
      !Number.isInteger(normalizedUserId) ||
      normalizedUserId <= 0
    ) {
      setError("Select a course and enter a valid user ID.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await assignAdminCourseInstructorMB(
        normalizedCourseId,
        normalizedUserId,
        instructorRole,
      );

      setInstructorUserId("");
      setMessage("Instructor assigned successfully.");

      await loadCourseInstructorsMB(normalizedCourseId);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleRemoveInstructorMB(
    instructor: CourseInstructorMB,
  ) {
    if (!selectedCourseId) return;

    if (
      !window.confirm(
        `Remove ${instructor.first_name} ${instructor.last_name} from this course?`,
      )
    ) {
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await removeAdminCourseInstructorMB(
        Number(selectedCourseId),
        instructor.user_id,
        instructor.role_code,
      );

      setMessage("Instructor assignment removed.");
      await loadCourseInstructorsMB(Number(selectedCourseId));
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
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
      key: "actions",
      title: "Actions",
      render: (course) => (
        <div className="action-list">
          {course.status === "draft" && canPublishCoursesMB && (
            <button
              type="button"
              disabled={isSubmitting}
              onClick={() =>
                void handleCourseStatusMB(course, "publish")
              }
            >
              Publish
            </button>
          )}

          {course.status === "published" && canPublishCoursesMB && (
            <button
              type="button"
              disabled={isSubmitting}
              onClick={() =>
                void handleCourseStatusMB(course, "unpublish")
              }
            >
              Unpublish
            </button>
          )}

          {course.status !== "archived" && canArchiveCoursesMB && (
            <button
              type="button"
              disabled={isSubmitting}
              onClick={() =>
                void handleCourseStatusMB(course, "archive")
              }
            >
              Archive
            </button>
          )}
        </div>
      ),
    },
  ];

  return (
    <section className="page-section">
      <h1>Manage Courses</h1>

      {error && <p className="form-error" role="alert">{error}</p>}
      {message && <p className="form-success">{message}</p>}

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

      {canAssignInstructorsMB && (
        <section className="page-section">
          <h2>Course instructor assignments</h2>

          <label htmlFor="instructor-course">
            Select course
          </label>

          <select
            id="instructor-course"
            value={selectedCourseId}
            onChange={(event) =>
              void handleSelectCourseMB(event.target.value)
            }
          >
            <option value="">Select a course</option>
            {result?.items.map((course) => (
              <option key={course.id} value={course.id}>
                {course.title} (ID: {course.id})
              </option>
            ))}
          </select>

          {selectedCourseId && (
            <>
              <form
                className="data-form"
                onSubmit={handleAssignInstructorMB}
              >
                <label htmlFor="instructor-user-id">
                  Instructor user ID
                </label>

                <input
                  id="instructor-user-id"
                  type="number"
                  min="1"
                  step="1"
                  value={instructorUserId}
                  onChange={(event) =>
                    setInstructorUserId(event.target.value)
                  }
                  required
                />

                <label htmlFor="instructor-role">
                  Course role
                </label>

                <select
                  id="instructor-role"
                  value={instructorRole}
                  onChange={(event) =>
                    setInstructorRole(
                      event.target.value as
                        | "instructor"
                        | "assistant_instructor",
                    )
                  }
                >
                  <option value="instructor">Instructor</option>
                  <option value="assistant_instructor">
                    Assistant Instructor
                  </option>
                </select>

                <button type="submit" disabled={isSubmitting}>
                  Assign instructor
                </button>
              </form>

              <h3>Assigned instructors</h3>

              {isLoadingInstructors ? (
                <p>Loading instructors...</p>
              ) : instructors.length === 0 ? (
                <p>No instructors assigned to this course.</p>
              ) : (
                <div className="data-list">
                  {instructors.map((instructor) => (
                    <article
                      className="data-card"
                      key={instructor.assignment_id}
                    >
                      <strong>
                        {instructor.first_name} {instructor.last_name}
                      </strong>

                      <p>{instructor.email}</p>
                      <p>Role: {instructor.role_code}</p>
                      <p>User ID: {instructor.user_id}</p>

                      <button
                        type="button"
                        disabled={isSubmitting}
                        onClick={() =>
                          void handleRemoveInstructorMB(instructor)
                        }
                      >
                        Remove instructor
                      </button>
                    </article>
                  ))}
                </div>
              )}
            </>
          )}
        </section>
      )}
    </section>
  );
}
