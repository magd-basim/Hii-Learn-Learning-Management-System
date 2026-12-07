import { useEffect, useState } from "react";
import type { CourseListResponseMB } from "../types/courseTypes";
import { getMyCoursesMB } from "../api/courseApi";
import CourseListMB from "../components/CourseList";
import LoadingSpinnerMB from "../../../components/feedback/LoadingSpinner";
import ErrorStateMB from "../../../components/feedback/ErrorState";
import EmptyStateMB from "../../../components/feedback/EmptyState";
import { handleApiErrorMB } from "../../../lib/axios";

export default function MyCoursesPageMB() {
  const [result, setResult] =
    useState<CourseListResponseMB | null>(null);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadMyCoursesMB() {
      try {
        const response = await getMyCoursesMB();

        if (isMountedMB) {
          setResult(response);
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

    void loadMyCoursesMB();

    return () => {
      isMountedMB = false;
    };
  }, []);

  if (isLoading) return <LoadingSpinnerMB />;

  if (error) return <ErrorStateMB message={error} />;

  return (
    <section className="page-section">
      <h1>My Courses</h1>

      {result?.items.length ? (
        <CourseListMB courses={result.items} />
      ) : (
        <EmptyStateMB
          title="No courses yet"
          description="Courses associated with your account will appear here."
        />
      )}
    </section>
  );
}
