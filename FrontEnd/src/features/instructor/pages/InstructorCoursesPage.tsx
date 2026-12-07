import { useEffect, useState } from "react";
import type { CourseMB } from "../../courses/types/courseTypes";
import { getInstructorCoursesMB } from "../api/instructorApi";
import { handleApiErrorMB } from "../../../lib/axios";
import { Link } from "react-router-dom";

export default function InstructorCoursesPageMB() {
  const [courses, setCourses] = useState<CourseMB[]>([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadCoursesMB() {
      try {
        const result = await getInstructorCoursesMB();

        if (isMountedMB) {
          setCourses(result.items);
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

    void loadCoursesMB();

    return () => {
      isMountedMB = false;
    };
  }, []);

  if (isLoading) return <p>Loading your courses...</p>;

  return (
    <section className="page-section">
      <header className="page-header">
        <div>
          <h1>My Courses</h1>
          <p>Courses available to your account.</p>
        </div>

        <Link to="/instructor/courses/create">
          Create course
        </Link>
      </header>

      {error && <p className="form-error">{error}</p>}

      {courses.length === 0 ? (
        <p>No courses were returned for this account.</p>
      ) : (
        <div className="course-grid">
          {courses.map((course) => (
            <article className="course-card" key={course.id}>
              <h2>{course.title}</h2>
              <p>{course.short_description ?? course.description}</p>
              <p>Status: {course.status}</p>
              <p>Visibility: {course.visibility}</p>

              <Link to={`/instructor/courses/${course.id}/edit`}>
                Edit course
              </Link>

              <Link to={`/instructor/courses/${course.id}/content`}>
                Manage content
              </Link>

              <Link to={`/instructor/courses/${course.id}/students`}>
                Students
              </Link>

              <Link to={`/instructor/courses/${course.id}/assignments`}>
                Assignments
              </Link>

              <Link to={`/instructor/courses/${course.id}/progress`}>
                Student progress
              </Link>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
