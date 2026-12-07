import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import apiClientMB from "../../../lib/axios";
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

type StudentListResponseMB = {
  items: CourseStudentMB[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
};

export default function CourseStudentsPageMB() {
  const { courseId } = useParams<{ courseId: string }>();

  const [students, setStudents] = useState<CourseStudentMB[]>([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadStudentsMB() {
      if (!courseId) return;

      setIsLoading(true);
      setError("");

      try {
        const response = await apiClientMB.get<StudentListResponseMB>(
          `/courses/${Number(courseId)}/students`,
          {
            params: {
              page,
              page_size: 20,
              status: "active",
            },
          },
        );

        if (isMountedMB) {
          setStudents(response.data.items);
          setTotalPages(response.data.pages);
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

    void loadStudentsMB();

    return () => {
      isMountedMB = false;
    };
  }, [courseId, page]);

  return (
    <section className="page-section">
      <h1>Course Students</h1>

      {error && <p className="form-error">{error}</p>}

      {isLoading ? (
        <p>Loading students...</p>
      ) : students.length === 0 ? (
        <p>No active students were returned.</p>
      ) : (
        <div className="data-list">
          {students.map((student) => (
            <article className="data-card" key={student.enrollment_id}>
              <h2>
                {student.first_name} {student.last_name}
              </h2>
              <p>Username: {student.username}</p>
              <p>Email: {student.email}</p>
              <p>Enrollment status: {student.status}</p>
              <p>
                Enrolled: {new Date(
                  student.enrolled_at,
                ).toLocaleDateString()}
              </p>
            </article>
          ))}
        </div>
      )}

      <div className="pagination">
        <button
          type="button"
          disabled={page <= 1}
          onClick={() => setPage((current) => current - 1)}
        >
          Previous
        </button>

        <span>Page {page} of {totalPages}</span>

        <button
          type="button"
          disabled={page >= totalPages}
          onClick={() => setPage((current) => current + 1)}
        >
          Next
        </button>
      </div>
    </section>
  );
}
