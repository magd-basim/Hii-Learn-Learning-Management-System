
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import type { CourseMB } from "../../courses/types/courseTypes";

import type {
  StudentEnrollmentMB,
  StudentLearningOverviewMB,
} from "../types/studentTypes";

import {
  getEnrolledCourseDetailsMB,
  getMyEnrollmentsMB,
  getStudentLearningOverviewMB,
} from "../api/studentApi";

import { handleApiErrorMB } from "../../../lib/axios";

import "../student-workspace.css";

type StudentCourseCardMB = {
  enrollment: StudentEnrollmentMB;
  course: CourseMB;
  progress: StudentLearningOverviewMB | null;
};

export default function MyCoursesPageMB() {
  const [courses, setCourses] = useState<StudentCourseCardMB[]>([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadStudentCoursesMB() {
      setIsLoading(true);
      setError("");

      try {
        const [enrollmentResponseMB, learningOverviewMB] =
          await Promise.all([
            getMyEnrollmentsMB(1, 100, "active"),
            getStudentLearningOverviewMB(),
          ]);

        const courseCardsMB = await Promise.all(
          enrollmentResponseMB.items.map(async (enrollment) => {
            const courseMB = await getEnrolledCourseDetailsMB(
              enrollment.course_id,
            );

            const progressMB =
              learningOverviewMB.find(
                (item) => item.course_id === enrollment.course_id,
              ) ?? null;

            return {
              enrollment,
              course: courseMB,
              progress: progressMB,
            };
          }),
        );

        if (isMountedMB) {
          setCourses(courseCardsMB);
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

    void loadStudentCoursesMB();

    return () => {
      isMountedMB = false;
    };
  }, []);

  if (isLoading) {
    return (
      <section className="student-page">
        <header className="student-page-heading">
          <div>
            <span className="student-eyebrow">
              MY LEARNING
            </span>
            <h1>My courses</h1>
            <p>Loading your active course enrollments...</p>
          </div>
        </header>

        <div
          className="student-course-grid"
          aria-label="Loading courses"
          aria-busy="true"
        >
          {Array.from({ length: 3 }).map((_, index) => (
            <div
              className="student-course-card student-skeleton-card"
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
    <section className="student-page">
      <header className="student-page-heading">
        <div>
          <span className="student-eyebrow">
            MY LEARNING
          </span>
          <h1>My courses</h1>
          <p>
            Continue your learning journey and track your course
            progress.
          </p>
        </div>

        <Link
          className="student-secondary-action"
          to="/courses"
        >
          Browse catalog
        </Link>
      </header>

      <div className="student-list-summary">
        <div>
          <strong>{courses.length}</strong>
          <span>
            {courses.length === 1
              ? "Active course"
              : "Active courses"}
          </span>
        </div>
        <p>Courses with active enrollments.</p>
      </div>

      {error && (
        <div className="student-alert" role="alert">
          <strong>Your courses could not be loaded.</strong>
          <p>{error}</p>
        </div>
      )}

      {!error && courses.length === 0 ? (
        <div className="student-empty-state">
          <span aria-hidden="true">C</span>
          <h2>No active courses yet</h2>
          <p>
            You are not enrolled in any active courses at the moment.
            Browse the catalog to discover available courses.
          </p>
          <Link
            className="student-primary-action"
            to="/courses"
          >
            Browse course catalog
          </Link>
        </div>
      ) : (
        <div className="student-course-grid">
          {courses.map(({ enrollment, course, progress }) => {
            const progressMB = Math.min(
              100,
              Math.max(
                0,
                Number(progress?.progress_percentage ?? 0) || 0,
              ),
            );

            return (
              <article
                className="student-course-card student-enrolled-course-card"
                key={enrollment.id}
              >
                {course.thumbnail_url ? (
                  <img
                    className="student-course-thumbnail"
                    src={course.thumbnail_url}
                    alt=""
                    loading="lazy"
                  />
                ) : (
                  <div
                    className="student-course-thumbnail student-course-thumbnail-empty"
                    aria-hidden="true"
                  >
                    <span>Hii Learn</span>
                  </div>
                )}

                <div className="student-course-card-content">
                  <div className="student-course-card-top">
                    <span className="student-course-label">
                      ENROLLED COURSE
                    </span>
                    <span
                      className={`student-enrollment-status student-enrollment-status-${enrollment.status}`}
                    >
                      {enrollment.status}
                    </span>
                  </div>

                  <h2>{course.title}</h2>

                  <p className="student-course-description">
                    {course.short_description ||
                      course.description}
                  </p>

                  <div className="student-course-details">
                    <span>
                      Level: <strong>{course.level}</strong>
                    </span>
                    <span>
                      Language: <strong>{course.language}</strong>
                    </span>
                  </div>

                  <div className="student-progress-block">
                    <div className="student-progress-heading">
                      <span>Learning progress</span>
                      <strong>
                        {progress?.progress_percentage ?? 0}%
                      </strong>
                    </div>

                    <div
                      className="student-progress-track"
                      role="progressbar"
                      aria-label={`${course.title} progress`}
                      aria-valuemin={0}
                      aria-valuemax={100}
                      aria-valuenow={progressMB}
                    >
                      <span
                        className="student-progress-fill"
                        style={{ width: `${progressMB}%` }}
                      />
                    </div>

                    <p>
                      {progress?.completed_lessons ?? 0} of{" "}
                      {progress?.total_lessons ?? 0} lessons completed
                    </p>
                  </div>

                  <div className="student-course-card-footer">
                    <Link
                      className="student-card-action"
                      to={`/student/courses/${course.id}/learn`}
                    >
                      Continue learning
                    </Link>
                    <span>
                      Enrolled{" "}
                      {new Date(
                        enrollment.enrolled_at,
                      ).toLocaleDateString()}
                    </span>
                  </div>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}
