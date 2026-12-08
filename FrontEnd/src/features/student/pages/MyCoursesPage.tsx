import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import type {
  CourseMB,
} from "../../courses/types/courseTypes";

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
        const [enrollmentResponse, learningOverview] =
          await Promise.all([
            getMyEnrollmentsMB(1, 100, "active"),
            getStudentLearningOverviewMB(),
          ]);

        const courseCards = await Promise.all(
          enrollmentResponse.items.map(async (enrollment) => {
            const course = await getEnrolledCourseDetailsMB(
              enrollment.course_id,
            );

            const progress =
              learningOverview.find(
                (item) => item.course_id === enrollment.course_id,
              ) ?? null;

            return {
              enrollment,
              course,
              progress,
            };
          }),
        );

        if (isMountedMB) {
          setCourses(courseCards);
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
    return <p>Loading your courses...</p>;
  }

  return (
    <section className="page-section">
      <h1>My Courses</h1>

      {error && (
        <p className="form-error">{error}</p>
      )}

      {!error && courses.length === 0 && (
        <p>You are not enrolled in any active courses yet.</p>
      )}

      <div className="course-grid">
        {courses.map(({ enrollment, course, progress }) => (
          <article
            className="course-card"
            key={enrollment.id}
          >
            {course.thumbnail_url && (
              <img
                src={course.thumbnail_url}
                alt={course.title}
                className="course-thumbnail"
              />
            )}

            <h2>{course.title}</h2>

            <p>
              {course.short_description ||
                course.description}
            </p>

            <p>
              Enrollment status: {enrollment.status}
            </p>

            <p>
              Progress:{" "}
              {progress?.progress_percentage ?? 0}%
            </p>

            <p>
              Lessons completed:{" "}
              {progress?.completed_lessons ?? 0} /{" "}
              {progress?.total_lessons ?? 0}
            </p>

            <Link
              to={`/student/courses/${course.id}/learn`}
            >
              Continue learning
            </Link>
          </article>
        ))}
      </div>
    </section>
  );
}
