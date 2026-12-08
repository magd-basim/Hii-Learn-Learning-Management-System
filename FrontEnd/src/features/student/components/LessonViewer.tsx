import type { LessonMB } from "../../courses/types/courseTypes";

type LessonViewerPropsMB = {
  lesson: LessonMB;
};

export default function LessonViewerMB({
  lesson,
}: LessonViewerPropsMB) {
  return (
    <section className="ui-card lesson-viewer">
      <h1>{lesson.title}</h1>

      {lesson.description && <p>{lesson.description}</p>}

      <p>
        Duration: {lesson.duration_minutes} minutes
      </p>

      {lesson.content_type === "video" && lesson.video_url && (
        <div className="lesson-video">
          <video
            controls
            preload="metadata"
            src={lesson.video_url}
            width="100%"
          >
            Your browser does not support video playback.
          </video>
        </div>
      )}

      {lesson.content_type === "external" && lesson.video_url && (
        <p>
          <a
            className="ui-button"
            href={lesson.video_url}
            target="_blank"
            rel="noreferrer"
          >
            Open external lesson
          </a>
        </p>
      )}

      {lesson.content_type === "text" && (
        <article className="lesson-text">
          {lesson.content || "No lesson content available."}
        </article>
      )}
    </section>
  );
}