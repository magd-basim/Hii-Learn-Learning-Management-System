import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { getCourseStudentsMB } from "../api/instructorApi";

import { handleApiErrorMB } from "../../../lib/axios";

type CourseStudentMB = {
  enrollment_id: number;
  student_id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  status: string;
  enrolled_at: string;
  activated_at: string | null;
};

type EnrollmentStatusFilterMB =
  | "all"
  | "pending"
  | "active"
  | "completed"
  | "cancelled";

export default function CourseStudentsPageMB() {
  const { courseId } = useParams<{ courseId: string }>();

  const normalizedCourseIdMB = Number(courseId);

  const [students, setStudents] = useState<CourseStudentMB[]>([]);

  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(0);
  const [totalStudents, setTotalStudents] = useState(0);

  const [statusFilter, setStatusFilter] =
    useState<EnrollmentStatusFilterMB>("active");

  const [searchInput, setSearchInput] = useState("");

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadStudentsMB() {
      if (
        !courseId ||
        !Number.isInteger(normalizedCourseIdMB) ||
        normalizedCourseIdMB <= 0
      ) {
        setError("Invalid course identifier.");
        setIsLoading(false);
        return;
      }

      setIsLoading(true);
      setError("");

      try {
        const responseMB = await getCourseStudentsMB(
          normalizedCourseIdMB,
          page,
          20,
          statusFilter === "all" ? undefined : statusFilter,
        );

        if (!isMountedMB) {
          return;
        }

        setStudents(responseMB.items);
        setTotalPages(responseMB.pages);
        setTotalStudents(responseMB.total);
      } catch (requestError) {
        if (isMountedMB) {
          setError(handleApiErrorMB(requestError));
          setStudents([]);
        }
      } finally {
        if (isMountedMB) {
          setIsLoading(false);
        }
      }
    }

    void loadStudentsMB();

    return () => {
      isMountedMB = false;
    };
  }, [
    courseId,
    normalizedCourseIdMB,
    page,
    statusFilter,
  ]);

  const visibleStudentsMB = useMemo(() => {
    const normalizedSearchMB = searchInput.trim().toLowerCase();

    if (!normalizedSearchMB) {
      return students;
    }

    return students.filter((studentMB) => {
      const searchableValuesMB = [
        studentMB.first_name,
        studentMB.last_name,
        studentMB.username,
        studentMB.email,
        String(studentMB.student_id),
      ];

      return searchableValuesMB.some((valueMB) =>
        valueMB.toLowerCase().includes(normalizedSearchMB),
      );
    });
  }, [students, searchInput]);

  function handleStatusChangeMB(value: string) {
    setStatusFilter(value as EnrollmentStatusFilterMB);
    setPage(1);
  }

  return (
    <section className="instructor-page">
      <header className="instructor-page-heading">
        <div>
          <span className="instructor-eyebrow">
            STUDENT MANAGEMENT
          </span>

          <h1>Course students</h1>

          <p>
            Review enrolled learners and filter their enrollment status.
          </p>
        </div>

        {courseId && (
          <Link
            className="instructor-secondary-action"
            to={`/instructor/courses/${courseId}/progress`}
          >
            View learning progress
          </Link>
        )}
      </header>

      <div className="instructor-list-summary">
        <div>
          <strong>{totalStudents}</strong>
          <span>
            {statusFilter === "all"
              ? "Matching enrollments"
              : `${statusFilter} enrollments`}
          </span>
        </div>

        <p>
          Search applies to the students on the currently loaded page.
        </p>
      </div>

      <div className="filter-bar">
        <input
          type="search"
          value={searchInput}
          onChange={(event) => setSearchInput(event.target.value)}
          placeholder="Search this page by name, username, email, or ID"
          aria-label="Search students on the current page"
        />

        <select
          value={statusFilter}
          onChange={(event) =>
            handleStatusChangeMB(event.target.value)
          }
          aria-label="Filter enrollment status"
        >
          <option value="all">All enrollment statuses</option>
          <option value="pending">Pending</option>
          <option value="active">Active</option>
          <option value="completed">Completed</option>
          <option value="cancelled">Cancelled</option>
        </select>
      </div>

      {error && (
        <div className="instructor-alert" role="alert">
          <div>
            <strong>Student data could not be loaded.</strong>
            <p>{error}</p>
          </div>
        </div>
      )}

      {isLoading ? (
        <p>Loading students...</p>
      ) : visibleStudentsMB.length === 0 ? (
        <div className="instructor-empty-state">
          <h2>No matching students</h2>
          <p>
            No students match the current status and page search.
          </p>
        </div>
      ) : (
        <div className="data-list">
          {visibleStudentsMB.map((studentMB) => (
            <article
              className="data-card"
              key={studentMB.enrollment_id}
            >
              <div className="instructor-section-heading">
                <div>
                  <h2>
                    {studentMB.first_name} {studentMB.last_name}
                  </h2>

                  <p>{studentMB.email}</p>
                </div>

                <span
                  className={`instructor-status instructor-status-${studentMB.status}`}
                >
                  {studentMB.status}
                </span>
              </div>

              <dl className="details-list">
                <dt>Student ID</dt>
                <dd>{studentMB.student_id}</dd>

                <dt>Username</dt>
                <dd>{studentMB.username}</dd>

                <dt>Enrolled</dt>
                <dd>
                  {new Date(
                    studentMB.enrolled_at,
                  ).toLocaleString()}
                </dd>

                <dt>Activated</dt>
                <dd>
                  {studentMB.activated_at
                    ? new Date(
                        studentMB.activated_at,
                      ).toLocaleString()
                    : "Not activated"}
                </dd>

                <dt>Enrollment ID</dt>
                <dd>{studentMB.enrollment_id}</dd>
              </dl>
            </article>
          ))}
        </div>
      )}

      <div className="pagination">
        <button
          type="button"
          disabled={isLoading || page <= 1}
          onClick={() => setPage((currentMB) => currentMB - 1)}
        >
          Previous
        </button>

        <span>
          Page {page} of {Math.max(totalPages, 1)}
        </span>

        <button
          type="button"
          disabled={
            isLoading ||
            totalPages === 0 ||
            page >= totalPages
          }
          onClick={() => setPage((currentMB) => currentMB + 1)}
        >
          Next
        </button>
      </div>
    </section>
  );
}