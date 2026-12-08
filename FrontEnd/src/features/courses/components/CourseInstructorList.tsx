
import { useEffect, useState } from "react";

import type {
  PublicCourseInstructorMB,
} from "../types/courseTypes";

import {
  getPublicCourseInstructorsMB,
} from "../api/courseApi";

import { handleApiErrorMB } from "../../../lib/axios";

type CourseInstructorListPropsMB = {
  slug: string;
};

export default function CourseInstructorListMB({
  slug,
}: CourseInstructorListPropsMB) {
  const [instructors, setInstructors] = useState<
    PublicCourseInstructorMB[]
  >([]);

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadInstructorsMB() {
      setIsLoading(true);
      setError("");

      try {
        const response = await getPublicCourseInstructorsMB(slug);

        if (isMountedMB) {
          setInstructors(response);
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

    void loadInstructorsMB();

    return () => {
      isMountedMB = false;
    };
  }, [slug]);

  return (
    <section className="course-instructors">
      <h2>Course instructors</h2>

      {isLoading ? (
        <p>Loading instructors...</p>
      ) : error ? (
        <p className="form-error" role="alert">
          {error}
        </p>
      ) : instructors.length === 0 ? (
        <p>No instructor information is available.</p>
      ) : (
        <div className="data-list">
          {instructors.map((instructor) => (
            <article
              className="data-card"
              key={`${instructor.user_id}-${instructor.role_code}`}
            >
              <h3>
                {instructor.first_name} {instructor.last_name}
              </h3>

              <p>@{instructor.username}</p>

              <p>
                {instructor.role_code === "instructor"
                  ? "Instructor"
                  : "Assistant instructor"}
              </p>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
