import { Link } from "react-router-dom";
import type {
  CourseSectionMB,
  LessonMB,
} from "../../courses/types/courseTypes";

type CourseContentSidebarPropsMB = {
  courseId: number;
  sections: CourseSectionMB[];
  lessons: LessonMB[];
  currentLessonId?: number;
  completedLessonIds: number[];
};

export default function CourseContentSidebarMB({
  courseId,
  sections,
  lessons,
  currentLessonId,
  completedLessonIds,
}: CourseContentSidebarPropsMB) {
  const orderedSections = [...sections].sort(
    (first, second) => first.position - second.position,
  );

  return (
    <aside className="course-content-sidebar">
      <h3>Course content</h3>

      {orderedSections.map((section) => {
        const sectionLessons = lessons
          .filter((lesson) => lesson.section_id === section.id)
          .sort((first, second) => first.position - second.position);

        return (
          <section className="course-section-list" key={section.id}>
            <h4>{section.title}</h4>

            {sectionLessons.map((lesson) => (
              <Link
                key={lesson.id}
                to={`/student/courses/${courseId}/lessons/${lesson.id}`}
                className={
                  currentLessonId === lesson.id
                    ? "lesson-sidebar-link active"
                    : "lesson-sidebar-link"
                }
              >
                <span>
                  {completedLessonIds.includes(lesson.id) ? "✓ " : ""}
                  {lesson.title}
                </span>
                <small>{lesson.duration_minutes} min</small>
              </Link>
            ))}

            {sectionLessons.length === 0 && (
              <p>No published lessons.</p>
            )}
          </section>
        );
      })}
    </aside>
  );
}