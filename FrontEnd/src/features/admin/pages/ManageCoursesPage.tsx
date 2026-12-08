
import { useState, type FormEvent } from "react";

import apiClientMB from "../../../lib/axios";

import type { CourseMB } from "../../courses/types/courseTypes";

import { handleApiErrorMB } from "../../../lib/axios";

export default function ManageCoursesPageMB() {
  const [courseId, setCourseId] = useState("");
  const [course, setCourse] = useState<CourseMB | null>(null);

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  async function handleSearchMB(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const normalizedCourseId = Number(courseId);

    if (
      !Number.isInteger(normalizedCourseId) ||
      normalizedCourseId <= 0
    ) {
      setError("Enter a valid course ID.");
      setCourse(null);
      return;
    }

    setCourse(null);
    setError("");
    setIsLoading(true);

    try {
      const response = await apiClientMB.get<CourseMB>(
        `/courses/${normalizedCourseId}`,
      );

      setCourse(response.data);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <section className="page-section">
      <h1>Manage Courses</h1>

      <form className="data-form" onSubmit={handleSearchMB}>
        <label htmlFor="course-id">Course ID</label>

        <input
          id="course-id"
          type="number"
          min="1"
          step="1"
          value={courseId}
          onChange={(event) => setCourseId(event.target.value)}
          required
        />

        <button type="submit" disabled={isLoading}>
          {isLoading ? "Loading..." : "Find course"}
        </button>
      </form>

      {error && <p className="form-error">{error}</p>}

      {course && (
        <article className="data-card">
          <h2>{course.title}</h2>

          <p>ID: {course.id}</p>
          <p>Slug: {course.slug}</p>
          <p>Status: {course.status}</p>
          <p>Visibility: {course.visibility}</p>
          <p>Created by user: {course.created_by}</p>
          <p>{course.description}</p>
        </article>
      )}

      <p className="implementation-note">
        Global course listing and administrative course operations
        require additional backend endpoints or permission-scoped
        management operations.
      </p>
    </section>
  );
}
