
import { useEffect, useState, type FormEvent } from "react";

import { getAdminEnrollmentsMB } from "../api/adminApi";
import type { AdminPaginatedResponseMB } from "../types/adminTypes";
import type { EnrollmentMB } from "../../courses/types/courseTypes";

import TableMB from "../../../components/common/Table";
import type { TableColumnMB } from "../../../components/common/Table";
import StatusBadgeMB from "../../../components/common/StatusBadge";

import { handleApiErrorMB } from "../../../lib/axios";

export default function ManageEnrollmentsPageMB() {
  const [result, setResult] =
    useState<AdminPaginatedResponseMB<EnrollmentMB> | null>(null);

  const [courseIdInput, setCourseIdInput] = useState("");
  const [studentIdInput, setStudentIdInput] = useState("");
  const [statusFilter, setStatusFilter] = useState("");

  const [courseId, setCourseId] = useState<number | undefined>();
  const [studentId, setStudentId] = useState<number | undefined>();

  const [page, setPage] = useState(1);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  async function loadEnrollmentsMB(
    requestedPage = page,
    requestedCourseId = courseId,
    requestedStudentId = studentId,
    requestedStatus = statusFilter,
  ) {
    setIsLoading(true);
    setError("");

    try {
      const response = await getAdminEnrollmentsMB({
        page: requestedPage,
        page_size: 20,
        course_id: requestedCourseId,
        student_id: requestedStudentId,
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
    void loadEnrollmentsMB(
      page,
      courseId,
      studentId,
      statusFilter,
    );
  }, [page]);

  async function handleSearchMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    const normalizedCourseId = courseIdInput
      ? Number(courseIdInput)
      : undefined;

    const normalizedStudentId = studentIdInput
      ? Number(studentIdInput)
      : undefined;

    if (
      normalizedCourseId !== undefined &&
      (!Number.isInteger(normalizedCourseId) ||
        normalizedCourseId <= 0)
    ) {
      setError("Enter a valid course ID.");
      return;
    }

    if (
      normalizedStudentId !== undefined &&
      (!Number.isInteger(normalizedStudentId) ||
        normalizedStudentId <= 0)
    ) {
      setError("Enter a valid student ID.");
      return;
    }

    setCourseId(normalizedCourseId);
    setStudentId(normalizedStudentId);
    setPage(1);

    await loadEnrollmentsMB(
      1,
      normalizedCourseId,
      normalizedStudentId,
      statusFilter,
    );
  }

  async function handleStatusFilterMB(value: string) {
    setStatusFilter(value);
    setPage(1);

    await loadEnrollmentsMB(
      1,
      courseId,
      studentId,
      value,
    );
  }

  const columns: TableColumnMB<EnrollmentMB>[] = [
    {
      key: "id",
      title: "Enrollment ID",
      render: (enrollment) => enrollment.id,
    },
    {
      key: "course",
      title: "Course ID",
      render: (enrollment) => enrollment.course_id,
    },
    {
      key: "student",
      title: "Student ID",
      render: (enrollment) => enrollment.student_id,
    },
    {
      key: "status",
      title: "Status",
      render: (enrollment) => (
        <StatusBadgeMB status={enrollment.status} />
      ),
    },
    {
      key: "enrolled",
      title: "Enrolled at",
      render: (enrollment) =>
        new Date(enrollment.enrolled_at).toLocaleString(),
    },
    {
      key: "completed",
      title: "Completed at",
      render: (enrollment) =>
        enrollment.completed_at
          ? new Date(enrollment.completed_at).toLocaleString()
          : "-",
    },
  ];

  return (
    <section className="page-section">
      <h1>Manage Enrollments</h1>

      {error && <p className="form-error" role="alert">{error}</p>}

      <form className="filter-bar" onSubmit={handleSearchMB}>
        <input
          type="number"
          min="1"
          step="1"
          value={courseIdInput}
          onChange={(event) => setCourseIdInput(event.target.value)}
          placeholder="Course ID"
        />

        <input
          type="number"
          min="1"
          step="1"
          value={studentIdInput}
          onChange={(event) => setStudentIdInput(event.target.value)}
          placeholder="Student ID"
        />

        <select
          value={statusFilter}
          onChange={(event) =>
            void handleStatusFilterMB(event.target.value)
          }
        >
          <option value="">All statuses</option>
          <option value="pending">Pending</option>
          <option value="active">Active</option>
          <option value="completed">Completed</option>
          <option value="cancelled">Cancelled</option>
        </select>

        <button type="submit" disabled={isLoading}>
          Apply filters
        </button>
      </form>

      {isLoading ? (
        <p>Loading enrollments...</p>
      ) : result && result.items.length > 0 ? (
        <>
          <TableMB
            columns={columns}
            data={result.items}
            getRowKey={(enrollment) => enrollment.id}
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
        <p>No enrollments found.</p>
      )}
    </section>
  );
}
