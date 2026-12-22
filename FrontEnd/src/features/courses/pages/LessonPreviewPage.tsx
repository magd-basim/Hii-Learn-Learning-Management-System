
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
      setIsLoading(true);
      setError("");
      setLesson(null);

      const parsedLessonIdMB = Number(lessonId);

      if (
        !slug?.trim() ||
        !lessonId ||
        !Number.isSafeInteger(parsedLessonIdMB) ||
        parsedLessonIdMB <= 0
      ) {
        setError("Invalid lesson information.");
        setIsLoading(false);
        return;
      }

      try {
        const responseMB = await getLessonPreviewMB(
          parsedLessonIdMB,
        );

        if (isMountedMB) {
          setLesson(responseMB);
        }
      } catch (requestErrorMB) {
        if (isMountedMB) {
          setError(handleApiErrorMB(requestErrorMB));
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

  const courseUrlMB = `/courses/${encodeURIComponent(slug ?? "")}`;

  if (isLoading) {
    return (
      <section className="page-section" aria-busy="true">
        <LoadingSpinnerMB label="Loading lesson preview..." />
      </section>
    );
  }

  if (error || !lesson) {
    return (
      <section className="page-section">
        <Link to={courseUrlMB} className="home-text-link">
          ← Back to course
        </Link>

        <div className="mt-6">
          <ErrorStateMB
            title="Lesson preview unavailable"
            message={error || "Preview content is not available."}
          />
        </div>
      </section>
    );
  }

  return (
    <section className="page-section">
      <Link
        to={courseUrlMB}
        className="home-text-link"
      >
        ← Back to course
      </Link>

      <article className="mt-6">
        <p className="preview-label">
          Lesson Preview
        </p>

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
            <div className="whitespace-pre-wrap">
              {lesson.content}
            </div>
          </section>
        )}

        {lesson.content_type === "video" && lesson.video_url && (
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

        {lesson.content_type === "external" && (
          <section>
            <h2>External learning content</h2>

            {lesson.video_url ? (
              <a
                href={lesson.video_url}
                target="_blank"
                rel="noopener noreferrer"
              >
                Open external learning resource
              </a>
            ) : (
              <p>
                External learning content is not available.
              </p>
            )}
          </section>
        )}

        {!lesson.content && !lesson.video_url && (
          <p>Preview content is not available.</p>
        )}
      </article>
    </section>
  );
}
