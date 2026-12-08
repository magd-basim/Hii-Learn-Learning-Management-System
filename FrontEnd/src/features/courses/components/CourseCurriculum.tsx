import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import type {
  CourseSectionMB,
  LessonMB,
} from "../types/courseTypes";
import {
  getPublicCourseSectionsMB,
  getPublicSectionLessonsMB,
} from "../api/courseApi";
import { handleApiErrorMB } from "../../../lib/axios";

type CourseCurriculumPropsMB = {
  courseId: number;
  courseSlug: string;
};

type SectionWithLessonsMB = {
  section: CourseSectionMB;
  lessons: LessonMB[];
};

export default function CourseCurriculumMB({
  courseId,
  courseSlug,
}: CourseCurriculumPropsMB) {
  const [sections, setSections] = useState<
    SectionWithLessonsMB[]
  >([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadCurriculumMB() {
      setIsLoading(true);
      setError("");

      try {
        const sectionItems =
          await getPublicCourseSectionsMB(courseId);

        const sectionResults = await Promise.all(
          sectionItems.map(async (section) => ({
            section,
            lessons: await getPublicSectionLessonsMB(section.id),
          })),
        );

        if (isMountedMB) {
          setSections(sectionResults);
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

    void loadCurriculumMB();

    return () => {
      isMountedMB = false;
    };
  }, [courseId]);

  if (isLoading) {
    return (
      <section className="course-curriculum" aria-busy="true">
        <h2>Course curriculum</h2>
        <p>Loading curriculum...</p>
      </section>
    );
  }

  if (error) {
    return (
      <section className="course-curriculum">
        <h2>Course curriculum</h2>
        <p className="form-error" role="alert">{error}</p>
      </section>
    );
  }

  return (
    <section className="course-curriculum">
      <h2>Course curriculum</h2>

      {sections.length === 0 ? (
        <p>Course curriculum is not available.</p>
      ) : (
        sections.map(({ section, lessons }) => (
          <article key={section.id} className="curriculum-section">
            <h3>{section.title}</h3>

            {section.description && <p>{section.description}</p>}

            {lessons.length === 0 ? (
              <p>No preview lessons are available in this section.</p>
            ) : (
              <ul>
                {lessons.map((lesson) => (
                  <li key={lesson.id}>
                    <Link
                      to={`/courses/${encodeURIComponent(courseSlug)}/lessons/${lesson.id}/preview`}
                    >
                      {lesson.title}
                    </Link>

                    <span className="preview-label">Preview</span>
                    <span>{lesson.duration_minutes} min</span>
                  </li>
                ))}
              </ul>
            )}
          </article>
        ))
      )}
    </section>
  );
}
