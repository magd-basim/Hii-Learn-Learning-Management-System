import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import type { LessonMB } from "../types/courseTypes";
import { getLessonPreviewMB } from "../api/courseApi";

import LoadingSpinnerMB from "../../../components/feedback/LoadingSpinner";
import ErrorStateMB from "../../../components/feedback/ErrorState";
import { handleApiErrorMB } from "../../../lib/axios";

export default function LessonPreviewPageMB() {
  const { slug, lessonId } = useParams<{
    slug: string;
    lessonId: string;
  }>();

  const [lesson, setLesson] = useState<LessonMB | null>(null);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadLessonPreviewMB() {
      const parsedLessonId = Number(lessonId);

      if (
        !slug ||
        !lessonId ||
        !Number.isInteger(parsedLessonId) ||
        parsedLessonId <= 0
      ) {
        setError("Invalid lesson information.");
        setIsLoading(false);
        return;
      }

      try {
        const response = await getLessonPreviewMB(parsedLessonId);

        if (isMountedMB) {
          setLesson(response);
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

    void loadLessonPreviewMB();

    return () => {
      isMountedMB = false;
    };
  }, [slug, lessonId]);

  if (isLoading) {
    return <LoadingSpinnerMB label="Loading lesson preview..." />;
  }

  if (error || !lesson) {
    return (
      <section className="page-section">
        <Link to={`/courses/${encodeURIComponent(slug ?? "")}`}>
          Back to course
        </Link>

        <ErrorStateMB message={error || "Lesson preview is unavailable."} />
      </section>
    );
  }

  return (
    <section className="page-section">
      <Link to={`/courses/${encodeURIComponent(slug ?? "")}`}>
        Back to course
      </Link>

      <article>
        <p className="preview-label">Lesson Preview</p>

        <h1>{lesson.title}</h1>

        {lesson.description && (
          <p>{lesson.description}</p>
        )}

        <p>
          Duration: {lesson.duration_minutes} min
        </p>

        {lesson.content_type === "text" && lesson.content && (
          <section>
            <h2>Lesson content</h2>
            <div>{lesson.content}</div>
          </section>
        )}

        {lesson.video_url && (
          <section>
            <h2>Lesson video</h2>
            <p>
              <a
                href={lesson.video_url}
                target="_blank"
                rel="noopener noreferrer"
              >
                Open lesson video
              </a>
            </p>
          </section>
        )}

        {lesson.content_type === "external" && lesson.video_url && (
          <p>
            This lesson contains external learning content.
          </p>
        )}

        {!lesson.content && !lesson.video_url && (
          <p>Preview content is not available.</p>
        )}
      </article>
    </section>
  );
}
