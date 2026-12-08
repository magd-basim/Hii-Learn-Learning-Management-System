import { Link } from "react-router-dom";

type LessonNavigationPropsMB = {
  courseId: number;
  previousLessonId: number | null;
  nextLessonId: number | null;
};

export default function LessonNavigationMB({
  courseId,
  previousLessonId,
  nextLessonId,
}: LessonNavigationPropsMB) {
  return (
    <div className="lesson-navigation">
      {previousLessonId ? (
        <Link
          className="ui-button ui-button-secondary"
          to={`/student/courses/${courseId}/lessons/${previousLessonId}`}
        >
          Previous lesson
        </Link>
      ) : (
        <span />
      )}

      {nextLessonId ? (
        <Link
          className="ui-button"
          to={`/student/courses/${courseId}/lessons/${nextLessonId}`}
        >
          Next lesson
        </Link>
      ) : (
        <span>End of course content</span>
      )}
    </div>
  );
}