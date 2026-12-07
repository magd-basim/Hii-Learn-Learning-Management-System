
import type { CourseMB } from "../types/courseTypes";

type CourseDetailsHeaderPropsMB = {
  course: CourseMB;
};

export default function CourseDetailsHeaderMB({
  course,
}: CourseDetailsHeaderPropsMB) {
  return (
    <header className="course-details-header">
      {course.thumbnail_url && (
        <img
          src={course.thumbnail_url}
          alt={course.title}
          className="course-details-thumbnail"
        />
      )}

      <div>
        <h1>{course.title}</h1>
        <p>{course.short_description}</p>
        <p>
          {course.level.replaceAll("_", " ")} ·{" "}
          {course.language.toUpperCase()}
        </p>
        <p>
          {course.is_free ? "Free course" : `Price: ${course.price}`}
        </p>
      </div>
    </header>
  );
}
