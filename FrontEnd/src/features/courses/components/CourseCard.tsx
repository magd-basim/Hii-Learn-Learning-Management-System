import { Link } from "react-router-dom";
import type { CourseMB } from "../types/courseTypes";

type CourseCardPropsMB = {
  course: CourseMB;
};

export default function CourseCardMB({
  course,
}: CourseCardPropsMB) {
  return (
    <article className="course-card">
      <Link to={`/courses/${course.slug}`}>
        {course.thumbnail_url ? (
          <img
            src={course.thumbnail_url}
            alt={course.title}
            className="course-thumbnail"
          />
        ) : (
          <div className="course-thumbnail course-thumbnail-empty">
            Hii Learn
          </div>
        )}
      </Link>

      <div className="course-card-content">
        <h2>
          <Link to={`/courses/${course.slug}`}>
            {course.title}
          </Link>
        </h2>

        <p>
          {course.short_description ?? course.description}
        </p>

        <div className="course-card-meta">
          <span>{course.level.replaceAll("_", " ")}</span>
          <span>{course.language.toUpperCase()}</span>
          <span>
            {course.is_free
              ? "Free"
              : `${course.price}`}
          </span>
        </div>

        <Link
          className="course-card-link"
          to={`/courses/${course.slug}`}
        >
          View course
        </Link>
      </div>
    </article>
  );
}
