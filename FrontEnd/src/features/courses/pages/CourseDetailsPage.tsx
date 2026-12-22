
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import type { CourseMB } from "../types/courseTypes";
import { getCourseDetailsMB } from "../api/courseApi";

import CourseDetailsHeaderMB from "../components/CourseDetailsHeader";
import CourseCurriculumMB from "../components/CourseCurriculum";
import CourseEnrollmentButtonMB from "../../enrollments/components/CourseEnrollmentButton";

import LoadingSpinnerMB from "../../../components/feedback/LoadingSpinner";
import ErrorStateMB from "../../../components/feedback/ErrorState";

import { handleApiErrorMB } from "../../../lib/axios";

export default function CourseDetailsPageMB() {
  const { slug } = useParams<{ slug: string }>();

  const [course, setCourse] = useState<CourseMB | null>(null);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadCourseMB() {
      setIsLoading(true);
      setError("");
      setCourse(null);

      if (!slug?.trim()) {
        setError("Course identifier is missing.");
        setIsLoading(false);
        return;
      }

      try {
        const responseMB = await getCourseDetailsMB(slug);

        if (isMountedMB) {
          setCourse(responseMB);
        }
      } catch (requestErrorMB) {
        if (isMountedMB) {
          setError(handleApiErrorMB(requestErrorMB));
        }
      } finally {
        if (isMountedMB) {
          setIsLoading(false);
        }
      }
    }

    void loadCourseMB();

    return () => {
      isMountedMB = false;
    };
  }, [slug]);

  if (isLoading) {
    return (
      <section className="page-section" aria-busy="true">
        <LoadingSpinnerMB label="Loading course details..." />
      </section>
    );
  }

  if (error || !course) {
    return (
      <section className="page-section">
        <Link to="/courses" className="home-text-link">
          Back to courses
        </Link>

        <div className="mt-6">
          <ErrorStateMB
            title="Unable to load course"
            message={error || "Course not found."}
          />
        </div>
      </section>
    );
  }

  return (
    <section className="page-section">
      <Link
        to="/courses"
        className="home-text-link"
      >
        ← Back to courses
      </Link>

      <CourseDetailsHeaderMB course={course} />

      <section className="course-description">
        <h2>About this course</h2>
        <p>{course.description}</p>
      </section>

      <CourseEnrollmentButtonMB courseId={course.id} />

      <CourseCurriculumMB
        courseId={course.id}
        courseSlug={course.slug}
      />
    </section>
  );
}
