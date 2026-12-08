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
      if (!slug) {
        setError("Course identifier is missing.");
        setIsLoading(false);
        return;
      }

      try {
        const response = await getCourseDetailsMB(slug);

        if (isMountedMB) {
          setCourse(response);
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

    void loadCourseMB();

    return () => {
      isMountedMB = false;
    };
  }, [slug]);

  if (isLoading) {
    return <LoadingSpinnerMB label="Loading course details..." />;
  }

  if (error || !course) {
    return (
      <ErrorStateMB
        message={error || "Course not found."}
      />
    );
  }

  return (
    <section className="page-section">
      <Link to="/courses">← Back to courses</Link>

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
