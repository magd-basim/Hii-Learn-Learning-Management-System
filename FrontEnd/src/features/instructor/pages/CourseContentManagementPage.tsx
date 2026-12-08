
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
  getCurrentUserPermissionsMB,
} from "../../auth/api/authApi";

import {
  createCourseSectionMB,
  createLessonMB,
  deleteCourseSectionMB,
  deleteLessonMB,
  updateCourseSectionMB,
  publishLessonMB,
  unpublishLessonMB,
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
  const [coursePermissions, setCoursePermissions] = useState<string[]>([]);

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

  function hasCoursePermissionMB(permission: string): boolean {
    return coursePermissions.includes(permission);
  }

  async function loadContentMB() {
    if (!courseId) {
      setError("Course ID is missing.");
      setIsLoading(false);
      return;
    }

    const normalizedCourseId = Number(courseId);

    if (
      !Number.isInteger(normalizedCourseId) ||
      normalizedCourseId <= 0
    ) {
      setError("Invalid course ID.");
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    setError("");

    try {
      const [
        sectionItems,
        permissionItems,
      ] = await Promise.all([
        getCourseSectionsMB(normalizedCourseId),
        getCurrentUserPermissionsMB(
          "course",
          normalizedCourseId,
        ),
      ]);

      const contentItems = await Promise.all(
        sectionItems.map(async (section) => ({
          section,
          lessons: await getSectionLessonsMB(section.id),
        })),
      );

      setSections(contentItems);

      setCoursePermissions(
        permissionItems.map((item) => item.code),
      );

      const hasSelectedSection = contentItems.some(
        (item) =>
          String(item.section.id) === selectedSectionId,
      );

      if (!hasSelectedSection) {
        setSelectedSectionId(
          contentItems.length > 0
            ? String(contentItems[0].section.id)
            : "",
        );
      }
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
        title: sectionTitle.trim(),
        description: sectionDescription.trim() || null,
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

    if (!hasCoursePermissionMB("lesson.create")) {
      setError("You do not have permission to create lessons.");
      return;
    }

    if (!selectedSectionId) {
      setError("Select a section before creating a lesson.");
      return;
    }

    if (
      (lessonType === "video" || lessonType === "external") &&
      !videoUrl.trim()
    ) {
      setError("Video and external lessons require a URL.");
      return;
    }

    const normalizedDuration = Number(duration);

    if (
      !Number.isInteger(normalizedDuration) ||
      normalizedDuration < 0
    ) {
      setError("Lesson duration must be a non-negative integer.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await createLessonMB(Number(selectedSectionId), {
        title: lessonTitle.trim(),
        content: lessonContent.trim() || null,
        content_type: lessonType,
        video_url: videoUrl.trim() || null,
        duration_minutes: normalizedDuration,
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
    const targetSection = sections.find(
      (item) => item.section.id === sectionId,
    );

    if (!targetSection) return;

    if (targetSection.lessons.length > 0) {
      setError(
        "Delete all lessons in this section before deleting the section.",
      );
      return;
    }

    if (!window.confirm("Delete this empty section?")) {
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await deleteCourseSectionMB(sectionId);

      if (selectedSectionId === String(sectionId)) {
        setSelectedSectionId("");
      }

      setMessage("Section deleted.");

      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleDeleteLessonMB(lessonId: number) {
    if (!hasCoursePermissionMB("lesson.delete")) {
      setError("You do not have permission to delete lessons.");
      return;
    }

    if (!window.confirm("Delete this lesson?")) return;

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await deleteLessonMB(lessonId);

      setMessage("Lesson deleted.");

      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handlePublishSectionMB(
    section: CourseSectionMB,
  ) {
    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await updateCourseSectionMB(section.id, {
        is_published: !section.is_published,
      });

      setMessage(
        section.is_published
          ? "Section unpublished."
          : "Section published.",
      );

      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handlePublishLessonMB(lessonId: number) {
    if (!hasCoursePermissionMB("course.publish")) {
      setError("You do not have permission to publish lessons.");
      return;
    }

    const targetSection = sections.find(
      (item) =>
        item.lessons.some((lesson) => lesson.id === lessonId),
    );

    const targetLesson = targetSection?.lessons.find(
      (lesson) => lesson.id === lessonId,
    );

    if (!targetSection || !targetLesson) return;

    if (!targetSection.section.is_published) {
      setError("Publish the section before publishing its lessons.");
      return;
    }

    if (
      targetLesson.content_type === "text" &&
      !targetLesson.content?.trim()
    ) {
      setError("Text lessons require lesson content.");
      return;
    }

    if (
      ["video", "external"].includes(targetLesson.content_type) &&
      !targetLesson.video_url
    ) {
      setError("Video and external lessons require a URL.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await publishLessonMB(lessonId);

      setMessage("Lesson published.");

      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleUnpublishLessonMB(lessonId: number) {
    if (!hasCoursePermissionMB("course.publish")) {
      setError("You do not have permission to unpublish lessons.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await unpublishLessonMB(lessonId);

      setMessage("Lesson unpublished.");

      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function moveSectionMB(
    index: number,
    direction: -1 | 1,
  ) {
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
    if (!hasCoursePermissionMB("lesson.update")) {
      setError("You do not have permission to reorder lessons.");
      return;
    }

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

  if (isLoading) {
    return <p>Loading course content...</p>;
  }

  return (
    <section className="page-section">
      <h1>Course Content Management</h1>

      {error && <p className="form-error">{error}</p>}
      {message && <p className="form-success">{message}</p>}

      <form
        className="data-form"
        onSubmit={handleCreateSectionMB}
      >
        <h2>Create section</h2>

        <label>Section title</label>

        <input
          value={sectionTitle}
          onChange={(event) =>
            setSectionTitle(event.target.value)
          }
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

      {hasCoursePermissionMB("lesson.create") && (
        <form
          className="data-form"
          onSubmit={handleCreateLessonMB}
        >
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
            onChange={(event) =>
              setLessonTitle(event.target.value)
            }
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
            onChange={(event) =>
              setLessonContent(event.target.value)
            }
          />

          {lessonType !== "text" && (
            <>
              <label>Video or external URL</label>

              <input
                type="url"
                value={videoUrl}
                onChange={(event) =>
                  setVideoUrl(event.target.value)
                }
                required
              />
            </>
          )}

          <label>Duration in minutes</label>

          <input
            type="number"
            min="0"
            step="1"
            value={duration}
            onChange={(event) =>
              setDuration(event.target.value)
            }
          />

          <label>
            <input
              type="checkbox"
              checked={isPreview}
              onChange={(event) =>
                setIsPreview(event.target.checked)
              }
            />
            Allow preview
          </label>

          <button type="submit" disabled={isSubmitting}>
            Create lesson
          </button>
        </form>
      )}

      <h2>Sections and lessons</h2>

      {sections.length === 0 ? (
        <p>No sections have been created.</p>
      ) : (
        sections.map(({ section, lessons }, sectionIndex) => (
          <article className="data-card" key={section.id}>
            <h3>
              {section.position}. {section.title}
            </h3>

            <p>{section.description}</p>

            <p>
              Section status:{" "}
              {section.is_published ? "Published" : "Draft"}
            </p>

            <div className="form-actions">
              <button
                type="button"
                disabled={sectionIndex === 0 || isSubmitting}
                onClick={() =>
                  void moveSectionMB(sectionIndex, -1)
                }
              >
                Move up
              </button>

              <button
                type="button"
                disabled={
                  sectionIndex === sections.length - 1 ||
                  isSubmitting
                }
                onClick={() =>
                  void moveSectionMB(sectionIndex, 1)
                }
              >
                Move down
              </button>

              <button
                type="button"
                disabled={isSubmitting}
                onClick={() =>
                  void handlePublishSectionMB(section)
                }
              >
                {section.is_published
                  ? "Unpublish section"
                  : "Publish section"}
              </button>

              <button
                type="button"
                disabled={isSubmitting}
                onClick={() =>
                  void handleDeleteSectionMB(section.id)
                }
              >
                Delete section
              </button>
            </div>

            {lessons.length === 0 ? (
              <p>No lessons in this section.</p>
            ) : (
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
                      {hasCoursePermissionMB("lesson.update") && (
                        <>
                          <button
                            type="button"
                            disabled={
                              lessonIndex === 0 || isSubmitting
                            }
                            onClick={() =>
                              void moveLessonMB(
                                section.id,
                                lessonIndex,
                                -1,
                              )
                            }
                          >
                            Move up
                          </button>

                          <button
                            type="button"
                            disabled={
                              lessonIndex === lessons.length - 1 ||
                              isSubmitting
                            }
                            onClick={() =>
                              void moveLessonMB(
                                section.id,
                                lessonIndex,
                                1,
                              )
                            }
                          >
                            Move down
                          </button>
                        </>
                      )}

                      {hasCoursePermissionMB("course.publish") &&
                        (lesson.is_published ? (
                          <button
                            type="button"
                            disabled={isSubmitting}
                            onClick={() =>
                              void handleUnpublishLessonMB(lesson.id)
                            }
                          >
                            Unpublish
                          </button>
                        ) : (
                          <button
                            type="button"
                            disabled={
                              !section.is_published || isSubmitting
                            }
                            onClick={() =>
                              void handlePublishLessonMB(lesson.id)
                            }
                          >
                            Publish
                          </button>
                        ))}

                      {hasCoursePermissionMB("lesson.delete") && (
                        <button
                          type="button"
                          disabled={isSubmitting}
                          onClick={() =>
                            void handleDeleteLessonMB(lesson.id)
                          }
                        >
                          Delete
                        </button>
                      )}
                    </div>
                  </li>
                ))}
              </ol>
            )}
          </article>
        ))
      )}
    </section>
  );
}
