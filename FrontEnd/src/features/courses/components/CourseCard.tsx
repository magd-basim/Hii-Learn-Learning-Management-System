import {
  useEffect,
  useState,
} from "react";

import { Link } from "react-router-dom";

import type { CourseMB } from "../types/courseTypes";

type CourseCardPropsMB = {
  course: CourseMB;
};

export default function CourseCardMB({
  course,
}: CourseCardPropsMB) {
  const [hasThumbnailError, setHasThumbnailError] =
    useState(false);

  useEffect(() => {
    setHasThumbnailError(false);
  }, [course.thumbnail_url]);

  const hasThumbnail =
    Boolean(course.thumbnail_url) &&
    !hasThumbnailError;

  return (
    <article className="course-card">
      <Link
        to={`/courses/${course.slug}`}
        className="course-card-thumbnail-link"
        aria-label={`View ${course.title}`}
      >
        {hasThumbnail ? (
          <img
            src={course.thumbnail_url ?? undefined}
            alt={`${course.title} course thumbnail`}
            className="course-thumbnail"
            loading="lazy"
            decoding="async"
            onError={() => {
              setHasThumbnailError(true);
            }}
          />
        ) : (
          <div
            className="course-thumbnail course-thumbnail-empty"
            role="img"
            aria-label={`${course.title} thumbnail unavailable`}
          >
            <span>Hii Learn</span>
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
          <span>
            {course.level.replaceAll("_", " ")}
          </span>

          <span>
            {course.language.toUpperCase()}
          </span>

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