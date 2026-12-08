import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import { getCourseStudentProgressMB } from "../api/instructorApi";
import { handleApiErrorMB } from "../../../lib/axios";

type StudentProgressSummaryMB = {
  student_id: number;
  username: string;
  email: string;
  total_lessons: number;
  completed_lessons: number;
  progress_percentage: string | number;
  last_accessed_at: string | null;
};

type StudentProgressResponseMB = {
  items: StudentProgressSummaryMB[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
};

export default function StudentProgressPageMB() {
  const { courseId } = useParams<{
    courseId: string;
  }>();

  const [result, setResult] =
    useState<StudentProgressResponseMB | null>(null);

  const [page, setPage] = useState(1);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadStudentProgressMB() {
      if (!courseId) {
        setError("Course ID is missing.");
        setIsLoading(false);
        return;
      }

      setIsLoading(true);
      setError("");

      try {
        const response =
          await getCourseStudentProgressMB(
            Number(courseId),
            page,
            20,
          );

        if (isMountedMB) {
          setResult(
            response as StudentProgressResponseMB,
          );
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

    void loadStudentProgressMB();

    return () => {
      isMountedMB = false;
    };
  }, [courseId, page]);

  return (
    <section className="page-section">
      <h1>Student Progress</h1>

      {error && (
        <p className="form-error">{error}</p>
      )}

      {isLoading ? (
        <p>Loading student progress...</p>
      ) : !result || result.items.length === 0 ? (
        <p>No student progress records were returned.</p>
      ) : (
        <>
          <p>Total enrolled students: {result.total}</p>

          <div className="data-list">
            {result.items.map((student) => (
              <article
                className="data-card"
                key={student.student_id}
              >
                <h2>{student.username}</h2>

                <p>Email: {student.email}</p>

                <p>
                  Progress:{" "}
                  {student.progress_percentage}%
                </p>

                <p>
                  Completed lessons:{" "}
                  {student.completed_lessons} /{" "}
                  {student.total_lessons}
                </p>

                <p>
                  Last accessed:{" "}
                  {student.last_accessed_at
                    ? new Date(
                        student.last_accessed_at,
                      ).toLocaleString()
                    : "Not accessed yet"}
                </p>
              </article>
            ))}
          </div>

          <div className="pagination">
            <button
              type="button"
              disabled={page <= 1}
              onClick={() =>
                setPage((current) => current - 1)
              }
            >
              Previous
            </button>

            <span>
              Page {page} of {result.pages}
            </span>

            <button
              type="button"
              disabled={page >= result.pages}
              onClick={() =>
                setPage((current) => current + 1)
              }
            >
              Next
            </button>
          </div>
        </>
      )}
    </section>
  );
}
