
import { useEffect, useState, type FormEvent } from "react";
import { useParams } from "react-router-dom";

import type {
  CourseSectionMB,
  LessonMB,
} from "../../courses/types/courseTypes";

import {
  getCourseSectionsMB,
  getSectionLessonsMB,
} from "../../courses/api/courseApi";

import {
  createCourseSectionMB,
  createLessonMB,
  deleteCourseSectionMB,
  deleteLessonMB,
  publishLessonMB,
  reorderCourseSectionsMB,
  reorderLessonsMB,
} from "../api/instructorApi";

import { handleApiErrorMB } from "../../../lib/axios";

type SectionContentMB = {
  section: CourseSectionMB;
  lessons: LessonMB[];
};

export default function CourseContentManagementPageMB() {
  const { courseId } = useParams<{ courseId: string }>();

  const [sections, setSections] = useState<SectionContentMB[]>([]);
  const [sectionTitle, setSectionTitle] = useState("");
  const [sectionDescription, setSectionDescription] = useState("");
  const [selectedSectionId, setSelectedSectionId] = useState("");
  const [lessonTitle, setLessonTitle] = useState("");
  const [lessonContent, setLessonContent] = useState("");
  const [lessonType, setLessonType] = useState<
    "text" | "video" | "external"
  >("text");
  const [videoUrl, setVideoUrl] = useState("");
  const [duration, setDuration] = useState("0");
  const [isPreview, setIsPreview] = useState(false);

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function loadContentMB() {
    if (!courseId) return;

    setIsLoading(true);
    setError("");

    try {
      const sectionItems = await getCourseSectionsMB(
        Number(courseId),
      );

      const contentItems = await Promise.all(
        sectionItems.map(async (section) => ({
          section,
          lessons: await getSectionLessonsMB(section.id),
        })),
      );

      setSections(contentItems);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadContentMB();
  }, [courseId]);

  async function handleCreateSectionMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!courseId) return;

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await createCourseSectionMB(Number(courseId), {
        title: sectionTitle,
        description: sectionDescription || null,
      });

      setSectionTitle("");
      setSectionDescription("");
      setMessage("Section created successfully.");
      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleCreateLessonMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!selectedSectionId) {
      setError("Select a section before creating a lesson.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await createLessonMB(Number(selectedSectionId), {
        title: lessonTitle,
        content: lessonContent || null,
        content_type: lessonType,
        video_url: videoUrl || null,
        duration_minutes: Number(duration),
        is_preview: isPreview,
      });

      setLessonTitle("");
      setLessonContent("");
      setVideoUrl("");
      setDuration("0");
      setIsPreview(false);
      setMessage("Lesson created successfully.");
      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleDeleteSectionMB(sectionId: number) {
    if (!window.confirm("Delete this section and its content?")) {
      return;
    }

    try {
      await deleteCourseSectionMB(sectionId);
      setMessage("Section deleted.");
      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    }
  }

  async function handleDeleteLessonMB(lessonId: number) {
    if (!window.confirm("Delete this lesson?")) return;

    try {
      await deleteLessonMB(lessonId);
      setMessage("Lesson deleted.");
      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    }
  }

  async function handlePublishLessonMB(lessonId: number) {
    try {
      await publishLessonMB(lessonId);
      setMessage("Lesson published.");
      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    }
  }

  async function moveSectionMB(index: number, direction: -1 | 1) {
    if (!courseId) return;

    const nextIndex = index + direction;

    if (nextIndex < 0 || nextIndex >= sections.length) return;

    const reorderedSections = [...sections];
    const [movedSection] = reorderedSections.splice(index, 1);
    reorderedSections.splice(nextIndex, 0, movedSection);

    setSections(reorderedSections);

    try {
      await reorderCourseSectionsMB(
        Number(courseId),
        reorderedSections.map((item) => item.section.id),
      );
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
      await loadContentMB();
    }
  }

  async function moveLessonMB(
    sectionId: number,
    index: number,
    direction: -1 | 1,
  ) {
    const sectionIndex = sections.findIndex(
      (item) => item.section.id === sectionId,
    );

    if (sectionIndex < 0) return;

    const currentSection = sections[sectionIndex];
    const nextIndex = index + direction;

    if (
      nextIndex < 0 ||
      nextIndex >= currentSection.lessons.length
    ) {
      return;
    }

    const reorderedLessons = [...currentSection.lessons];
    const [movedLesson] = reorderedLessons.splice(index, 1);
    reorderedLessons.splice(nextIndex, 0, movedLesson);

    const nextSections = [...sections];
    nextSections[sectionIndex] = {
      ...currentSection,
      lessons: reorderedLessons,
    };

    setSections(nextSections);

    try {
      await reorderLessonsMB(
        sectionId,
        reorderedLessons.map((lesson) => lesson.id),
      );
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
      await loadContentMB();
    }
  }

  if (isLoading) return <p>Loading course content...</p>;

  return (
    <section className="page-section">
      <h1>Course Content Management</h1>

      {error && <p className="form-error">{error}</p>}
      {message && <p className="form-success">{message}</p>}

      <form className="data-form" onSubmit={handleCreateSectionMB}>
        <h2>Create section</h2>

        <label>Section title</label>
        <input
          value={sectionTitle}
          onChange={(event) => setSectionTitle(event.target.value)}
          minLength={2}
          maxLength={200}
          required
        />

        <label>Description</label>
        <textarea
          value={sectionDescription}
          onChange={(event) =>
            setSectionDescription(event.target.value)
          }
        />

        <button type="submit" disabled={isSubmitting}>
          Create section
        </button>
      </form>

      <form className="data-form" onSubmit={handleCreateLessonMB}>
        <h2>Create lesson</h2>

        <label>Section</label>
        <select
          value={selectedSectionId}
          onChange={(event) =>
            setSelectedSectionId(event.target.value)
          }
          required
        >
          <option value="">Select section</option>
          {sections.map(({ section }) => (
            <option key={section.id} value={section.id}>
              {section.title}
            </option>
          ))}
        </select>

        <label>Lesson title</label>
        <input
          value={lessonTitle}
          onChange={(event) => setLessonTitle(event.target.value)}
          minLength={2}
          maxLength={200}
          required
        />

        <label>Content type</label>
        <select
          value={lessonType}
          onChange={(event) =>
            setLessonType(
              event.target.value as "text" | "video" | "external",
            )
          }
        >
          <option value="text">Text</option>
          <option value="video">Video</option>
          <option value="external">External</option>
        </select>

        <label>Content</label>
        <textarea
          value={lessonContent}
          onChange={(event) => setLessonContent(event.target.value)}
        />

        <label>Video URL</label>
        <input
          type="url"
          value={videoUrl}
          onChange={(event) => setVideoUrl(event.target.value)}
        />

        <label>Duration in minutes</label>
        <input
          type="number"
          min="0"
          value={duration}
          onChange={(event) => setDuration(event.target.value)}
        />

        <label>
          <input
            type="checkbox"
            checked={isPreview}
            onChange={(event) => setIsPreview(event.target.checked)}
          />
          Allow preview
        </label>

        <button type="submit" disabled={isSubmitting}>
          Create lesson
        </button>
      </form>

      <h2>Sections and lessons</h2>

      {sections.map(({ section, lessons }, sectionIndex) => (
        <article className="data-card" key={section.id}>
          <h3>{section.position + 1}. {section.title}</h3>
          <p>{section.description}</p>

          <div className="form-actions">
            <button
              type="button"
              disabled={sectionIndex === 0}
              onClick={() => void moveSectionMB(sectionIndex, -1)}
            >
              Move up
            </button>

            <button
              type="button"
              disabled={sectionIndex === sections.length - 1}
              onClick={() => void moveSectionMB(sectionIndex, 1)}
            >
              Move down
            </button>

            <button
              type="button"
              onClick={() =>
                void handleDeleteSectionMB(section.id)
              }
            >
              Delete section
            </button>
          </div>

          <ol>
            {lessons.map((lesson, lessonIndex) => (
              <li key={lesson.id}>
                <strong>{lesson.title}</strong>
                {" — "}
                {lesson.content_type}
                {" — "}
                {lesson.duration_minutes} minutes
                {" — "}
                {lesson.is_published ? "Published" : "Draft"}

                <div className="form-actions">
                  <button
                    type="button"
                    disabled={lessonIndex === 0}
                    onClick={() =>
                      void moveLessonMB(section.id, lessonIndex, -1)
                    }
                  >
                    Move up
                  </button>

                  <button
                    type="button"
                    disabled={lessonIndex === lessons.length - 1}
                    onClick={() =>
                      void moveLessonMB(section.id, lessonIndex, 1)
                    }
                  >
                    Move down
                  </button>

                  {!lesson.is_published && (
                    <button
                      type="button"
                      onClick={() =>
                        void handlePublishLessonMB(lesson.id)
                      }
                    >
                      Publish
                    </button>
                  )}

                  <button
                    type="button"
                    onClick={() =>
                      void handleDeleteLessonMB(lesson.id)
                    }
                  >
                    Delete
                  </button>
                </div>
              </li>
            ))}
          </ol>
        </article>
      ))}
    </section>
  );
}
