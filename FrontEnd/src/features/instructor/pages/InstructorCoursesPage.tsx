import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import type { CourseMB } from "../../courses/types/courseTypes";

import { getInstructorCoursesMB } from "../api/instructorApi";
import { getCurrentUserPermissionsMB } from "../../auth/api/authApi";
import { useAuthMB } from "../../auth/context/AuthContext";

import { handleApiErrorMB } from "../../../lib/axios";

import "../instructor.css";

type InstructorCourseItemMB = {
  course: CourseMB;
  permissions: string[];
};

export default function InstructorCoursesPageMB() {
  const { hasPermissionMB } = useAuthMB();

  const canCreateCourseMB = hasPermissionMB("course.create");

  const [courses, setCourses] = useState<InstructorCourseItemMB[]>(
    [],
  );

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadInstructorCoursesMB() {
      setIsLoading(true);
      setError("");

      try {
        const courseResponseMB = await getInstructorCoursesMB();

        const courseItemsMB = await Promise.all(
          courseResponseMB.items.map(async (course) => {
            const permissionItemsMB =
              await getCurrentUserPermissionsMB("course", course.id);

            return {
              course,
              permissions: permissionItemsMB.map(
                (permission) => permission.code,
              ),
            };
          }),
        );

        if (isMountedMB) {
          setCourses(courseItemsMB);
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

    void loadInstructorCoursesMB();

    return () => {
      isMountedMB = false;
    };
  }, []);

  if (isLoading) {
    return (
      <section className="instructor-page">
        <div className="instructor-page-heading">
          <div>
            <span className="instructor-eyebrow">
              INSTRUCTOR WORKSPACE
            </span>
            <h1>My courses</h1>
            <p>Loading courses available to your account...</p>
          </div>
        </div>

        <div
          className="instructor-course-grid"
          aria-busy="true"
          aria-label="Loading courses"
        >
          {Array.from({ length: 3 }).map((_, index) => (
            <div
              className="instructor-course-card instructor-skeleton-card"
              key={index}
            >
              <span />
              <span />
              <span />
            </div>
          ))}
        </div>
      </section>
    );
  }

  return (
    <section className="instructor-page">
      <header className="instructor-page-heading">
        <div>
          <span className="instructor-eyebrow">
            INSTRUCTOR WORKSPACE
          </span>
          <h1>My courses</h1>
          <p>
            Access your courses and manage their learning content.
          </p>
        </div>

        {canCreateCourseMB && (
          <Link
            className="instructor-primary-action"
            to="/instructor/courses/create"
          >
            <span aria-hidden="true">＋</span>
            Create course
          </Link>
        )}
      </header>

      <div className="instructor-list-summary">
        <div>
          <strong>{courses.length}</strong>
          <span>
            {courses.length === 1 ? "Course" : "Courses"} available
          </span>
        </div>
        <p>
          Course actions are displayed according to your permissions.
        </p>
      </div>

      {error && (
        <div className="instructor-alert" role="alert">
          <div>
            <strong>Unable to load your courses.</strong>
            <p>{error}</p>
          </div>
        </div>
      )}

      {!error && courses.length === 0 ? (
        <div className="instructor-empty-state">
          <span className="instructor-empty-icon" aria-hidden="true">
            C
          </span>
          <h2>No courses available</h2>
          <p>
            No courses have been returned for your account yet.
          </p>
          {canCreateCourseMB && (
            <Link
              className="instructor-primary-action"
              to="/instructor/courses/create"
            >
              Create your first course
            </Link>
          )}
        </div>
      ) : (
        <div className="instructor-course-grid">
          {courses.map(({ course, permissions }) => (
            <article
              className="instructor-course-card"
              key={course.id}
            >
              <div className="instructor-course-card-top">
                <span className="instructor-course-label">
                  COURSE #{course.id}
                </span>
                <span
                  className={`instructor-status instructor-status-${course.status}`}
                >
                  {course.status}
                </span>
              </div>

              {course.thumbnail_url ? (
                <img
                  className="instructor-course-thumbnail"
                  src={course.thumbnail_url}
                  alt=""
                  loading="lazy"
                />
              ) : (
                <div
                  className="instructor-course-thumbnail instructor-course-thumbnail-empty"
                  aria-hidden="true"
                >
                  <span>Hii Learn</span>
                </div>
              )}

              <div className="instructor-course-card-body">
                <h2>{course.title}</h2>

                <p className="instructor-course-description">
                  {course.short_description ||
                    course.description}
                </p>

                <div className="instructor-course-meta">
                  <span>
                    Visibility: <strong>{course.visibility}</strong>
                  </span>
                  <span>
                    Level: <strong>{course.level}</strong>
                  </span>
                </div>

                <div className="instructor-course-actions">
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

                  {(
                    permissions.includes("announcement.create") ||
                    permissions.includes("announcement.update") ||
                    permissions.includes("announcement.publish")
                  ) && (
                    <Link
                      to={`/instructor/courses/${course.id}/announcements`}
                    >
                      Announcements
                    </Link>
                  )}

                  {(
                    permissions.includes("discussion.create") ||
                    permissions.includes("discussion.update") ||
                    permissions.includes("discussion.close") ||
                    permissions.includes("discussion.delete")
                  ) && (
                    <Link
                      to={`/instructor/courses/${course.id}/discussions`}
                    >
                      Discussions
                    </Link>
                  )}
                </div>
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}