import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import type { CourseMB } from "../../courses/types/courseTypes";

import {
  getInstructorCoursesMB,
} from "../api/instructorApi";

import {
  getCurrentUserPermissionsMB,
} from "../../auth/api/authApi";

import {
  useAuthMB,
} from "../../auth/context/AuthContext";

import { handleApiErrorMB } from "../../../lib/axios";

type InstructorCourseItemMB = {
  course: CourseMB;
  permissions: string[];
};

export default function InstructorCoursesPageMB() {
  const { hasPermissionMB } = useAuthMB();

  const canCreateCourseMB =
    hasPermissionMB("course.create");

  const [courses, setCourses] = useState<
    InstructorCourseItemMB[]
  >([]);

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadCoursesMB() {
      setIsLoading(true);
      setError("");

      try {
        const result = await getInstructorCoursesMB();

        const courseItems = await Promise.all(
          result.items.map(async (course) => {
            const permissionItems =
              await getCurrentUserPermissionsMB(
                "course",
                course.id,
              );

            return {
              course,
              permissions: permissionItems.map(
                (item) => item.code,
              ),
            };
          }),
        );

        if (isMountedMB) {
          setCourses(courseItems);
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

  if (isLoading) {
    return <p>Loading your courses...</p>;
  }

  return (
    <section className="page-section">
      <header className="page-header">
        <div>
          <h1>My Courses</h1>
          <p>Courses available to your account.</p>
        </div>

        {canCreateCourseMB && (
          <Link to="/instructor/courses/create">
            Create course
          </Link>
        )}
      </header>

      {error && (
        <p className="form-error">{error}</p>
      )}

      {!error && courses.length === 0 ? (
        <p>No courses were returned for this account.</p>
      ) : (
        <div className="course-grid">
          {courses.map(({ course, permissions }) => (
            <article
              className="course-card"
              key={course.id}
            >
              <h2>{course.title}</h2>

              <p>
                {course.short_description ??
                  course.description}
              </p>

              <p>Status: {course.status}</p>
              <p>Visibility: {course.visibility}</p>

              <div className="form-actions">
                {permissions.includes("course.update") && (
                  <>
                    <Link
                      to={`/instructor/courses/${course.id}/edit`}
                    >
                      Edit course
                    </Link>

                    <Link
                      to={`/instructor/courses/${course.id}/content`}
                    >
                      Manage content
                    </Link>
                  </>
                )}

                {permissions.includes("enrollment.read") && (
                  <Link
                    to={`/instructor/courses/${course.id}/students`}
                  >
                    Students
                  </Link>
                )}

                {permissions.includes("assignment.read") && (
                  <Link
                    to={`/instructor/courses/${course.id}/assignments`}
                  >
                    Assignments
                  </Link>
                )}

                {permissions.includes("course.read") && (
                  <Link
                    to={`/instructor/courses/${course.id}/progress`}
                  >
                    Student progress
                  </Link>
                )}
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
