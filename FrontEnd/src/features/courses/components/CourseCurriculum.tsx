
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import type {
  CourseSectionMB,
  LessonMB,
} from "../types/courseTypes";
import {
  getCourseSectionsMB,
  getSectionLessonsMB,
} from "../api/courseApi";
import { handleApiErrorMB } from "../../../lib/axios";
import { useAuthMB } from "../../auth/context/AuthContext";

type CourseCurriculumPropsMB = {
  courseId: number;
};

type SectionWithLessonsMB = {
  section: CourseSectionMB;
  lessons: LessonMB[];
};

export default function CourseCurriculumMB({
  courseId,
}: CourseCurriculumPropsMB) {
  const { isAuthenticated } = useAuthMB();

  const [sections, setSections] = useState<
    SectionWithLessonsMB[]
  >([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadCurriculumMB() {
      if (!isAuthenticated) {
        setIsLoading(false);
        return;
      }

      try {
        const sectionItems = await getCourseSectionsMB(courseId);

        const sectionResults = await Promise.all(
          sectionItems.map(async (section) => ({
            section,
            lessons: await getSectionLessonsMB(section.id),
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
  }, [courseId, isAuthenticated]);

  if (!isAuthenticated) {
    return (
      <section className="course-curriculum">
        <h2>Course curriculum</h2>
        <p>
          <Link to="/login">
            Sign in
          </Link>
          {" "}to view the available sections and lessons.
        </p>
      </section>
    );
  }

  if (isLoading) return <p>Loading curriculum...</p>;
  if (error) return <p className="form-error">{error}</p>;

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

            <ul>
              {lessons.map((lesson) => (
                <li key={lesson.id}>
                  {lesson.title}
                  {lesson.is_preview && (
                    <span className="preview-label">Preview</span>
                  )}
                  <span>{lesson.duration_minutes} min</span>
                </li>
              ))}
            </ul>
          </article>
        ))
      )}
    </section>
  );
}
