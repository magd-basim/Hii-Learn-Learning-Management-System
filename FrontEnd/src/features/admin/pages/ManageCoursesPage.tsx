import { useState, type FormEvent } from "react";
import { getCourseDetailsMB } from "../../courses/api/courseApi";
import type { CourseMB } from "../../courses/types/courseTypes";
import { handleApiErrorMB } from "../../../lib/axios";

export default function ManageCoursesPageMB() {
  const [courseSlug, setCourseSlug] = useState("");
  const [course, setCourse] = useState<CourseMB | null>(null);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  async function handleSearchMB(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setCourse(null);
    setError("");
    setIsLoading(true);

    try {
      setCourse(await getCourseDetailsMB(courseSlug.trim()));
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
        <label htmlFor="course-slug">Public course slug</label>
        <input
          id="course-slug"
          value={courseSlug}
          onChange={(event) => setCourseSlug(event.target.value)}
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
          <p>Slug: {course.slug}</p>
          <p>Status: {course.status}</p>
          <p>Visibility: {course.visibility}</p>
          <p>Created by user: {course.created_by}</p>
          <p>{course.description}</p>
        </article>
      )}

      <p className="implementation-note">
        Global course listing and administrative course operations
        require additional backend endpoints.
      </p>
    </section>
  );
}
