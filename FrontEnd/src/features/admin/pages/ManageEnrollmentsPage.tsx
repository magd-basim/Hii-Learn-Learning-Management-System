import { useState, type FormEvent } from "react";
import apiClientMB from "../../../lib/axios";
import type { EnrollmentMB } from "../../courses/types/courseTypes";
import { handleApiErrorMB } from "../../../lib/axios";

export default function ManageEnrollmentsPageMB() {
  const [courseId, setCourseId] = useState("");
  const [enrollments, setEnrollments] = useState<EnrollmentMB[]>([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  async function handleSearchMB(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setEnrollments([]);
    setError("");
    setIsLoading(true);

    try {
      const response = await apiClientMB.get(
        `/courses/${Number(courseId)}/enrollments`,
        {
          params: {
            page: 1,
            page_size: 50,
          },
        },
      );

      setEnrollments(response.data.items);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <section className="page-section">
      <h1>Manage Course Enrollments</h1>

      <form className="data-form" onSubmit={handleSearchMB}>
        <label htmlFor="enrollment-course-id">Course ID</label>
        <input
          id="enrollment-course-id"
          type="number"
          min="1"
          value={courseId}
          onChange={(event) => setCourseId(event.target.value)}
          required
        />

        <button type="submit" disabled={isLoading}>
          {isLoading ? "Loading..." : "Load enrollments"}
        </button>
      </form>

      {error && <p className="form-error">{error}</p>}

      {enrollments.map((enrollment) => (
        <article className="data-card" key={enrollment.id}>
          <p>Enrollment ID: {enrollment.id}</p>
          <p>Student ID: {enrollment.student_id}</p>
          <p>Status: {enrollment.status}</p>
          <p>
            Enrolled: {new Date(
              enrollment.enrolled_at,
            ).toLocaleString()}
          </p>
        </article>
      ))}
    </section>
  );
}
