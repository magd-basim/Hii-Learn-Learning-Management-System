import {
  useEffect,
  useState,
  type FormEvent,
} from "react";

import { Link, useParams } from "react-router-dom";

import type {
  CourseSectionMB,
  LessonMB,
} from "../../courses/types/courseTypes";

import type {
  LessonMaterialMB,
} from "../../student/types/studentTypes";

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
  createLessonMaterialMB,
  deleteCourseSectionMB,
  deleteLessonMB,
  deleteLessonMaterialMB,
  getLessonMaterialsMB,
  publishLessonMB,
  reorderCourseSectionsMB,
  reorderLessonsMB,
  unpublishLessonMB,
  updateCourseSectionMB,
  updateLessonMB,
  uploadLearningFileMB,
} from "../api/instructorApi";

import { handleApiErrorMB } from "../../../lib/axios";

type LessonContentItemMB = {
  lesson: LessonMB;
  materials: LessonMaterialMB[];
  materialsUnavailable: boolean;
};

type SectionContentMB = {
  section: CourseSectionMB;
  lessons: LessonContentItemMB[];
};

type LessonFormMB = {
  title: string;
  description: string;
  content: string;
  content_type: "text" | "video" | "external";
  video_url: string;
  duration_minutes: string;
  is_preview: boolean;
};

const EMPTY_LESSON_FORM_MB: LessonFormMB = {
  title: "",
  description: "",
  content: "",
  content_type: "text",
  video_url: "",
  duration_minutes: "0",
  is_preview: false,
};

export default function CourseContentManagementPageMB() {
  const { courseId } = useParams<{ courseId: string }>();

  const normalizedCourseIdMB = Number(courseId);

  const [sections, setSections] = useState<SectionContentMB[]>([]);

  const [coursePermissions, setCoursePermissions] =
    useState<string[]>([]);

  const [sectionTitle, setSectionTitle] = useState("");
  const [sectionDescription, setSectionDescription] = useState("");

  const [editingSectionId, setEditingSectionId] =
    useState<number | null>(null);

  const [editingSectionTitle, setEditingSectionTitle] =
    useState("");

  const [editingSectionDescription, setEditingSectionDescription] =
    useState("");

  const [selectedSectionId, setSelectedSectionId] = useState("");

  const [lessonForm, setLessonForm] =
    useState<LessonFormMB>(EMPTY_LESSON_FORM_MB);

  const [editingLessonId, setEditingLessonId] =
    useState<number | null>(null);

  const [uploadingLessonId, setUploadingLessonId] =
    useState<number | null>(null);

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  function hasCoursePermissionMB(permission: string): boolean {
    return coursePermissions.includes(permission);
  }

  async function loadContentMB() {
    if (
      !courseId ||
      !Number.isInteger(normalizedCourseIdMB) ||
      normalizedCourseIdMB <= 0
    ) {
      setError("Invalid course identifier.");
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    setError("");

    try {
      const [
        sectionItemsMB,
        permissionItemsMB,
      ] = await Promise.all([
        getCourseSectionsMB(normalizedCourseIdMB),

        getCurrentUserPermissionsMB(
          "course",
          normalizedCourseIdMB,
        ),
      ]);

      const contentItemsMB = await Promise.all(
        sectionItemsMB.map(async (sectionMB) => {
          const lessonItemsMB =
            await getSectionLessonsMB(sectionMB.id);

          const lessonsMB = await Promise.all(
            lessonItemsMB.map(async (lessonMB) => {
              // The current materials GET service validates learner
              // publication access. Do not request draft lesson materials.
              if (
                !sectionMB.is_published ||
                !lessonMB.is_published
              ) {
                return {
                  lesson: lessonMB,
                  materials: [],
                  materialsUnavailable: true,
                };
              }

              try {
                const materialsMB =
                  await getLessonMaterialsMB(lessonMB.id);

                return {
                  lesson: lessonMB,
                  materials: materialsMB,
                  materialsUnavailable: false,
                };
              } catch {
                return {
                  lesson: lessonMB,
                  materials: [],
                  materialsUnavailable: true,
                };
              }
            }),
          );

          return {
            section: sectionMB,
            lessons: lessonsMB,
          };
        }),
      );

      setSections(contentItemsMB);

      setCoursePermissions(
        permissionItemsMB.map(
          (permissionMB) => permissionMB.code,
        ),
      );

      const selectedSectionExistsMB =
        contentItemsMB.some(
          (itemMB) =>
            String(itemMB.section.id) === selectedSectionId,
        );

      if (!selectedSectionExistsMB) {
        setSelectedSectionId(
          contentItemsMB.length > 0
            ? String(contentItemsMB[0].section.id)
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

    if (!hasCoursePermissionMB("course.update")) {
      setError("You do not have permission to manage course sections.");
      return;
    }

    if (sectionTitle.trim().length < 2) {
      setError("Section title must contain at least 2 characters.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await createCourseSectionMB(normalizedCourseIdMB, {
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

  function startSectionEditMB(sectionMB: CourseSectionMB) {
    if (!hasCoursePermissionMB("course.update")) {
      setError("You do not have permission to edit sections.");
      return;
    }

    setEditingSectionId(sectionMB.id);
    setEditingSectionTitle(sectionMB.title);
    setEditingSectionDescription(
      sectionMB.description ?? "",
    );
    setError("");
    setMessage("");
  }

  function cancelSectionEditMB() {
    setEditingSectionId(null);
    setEditingSectionTitle("");
    setEditingSectionDescription("");
  }

  async function handleSaveSectionMB(
    event: FormEvent<HTMLFormElement>,
    sectionIdMB: number,
  ) {
    event.preventDefault();

    if (!hasCoursePermissionMB("course.update")) {
      setError("You do not have permission to edit sections.");
      return;
    }

    if (editingSectionTitle.trim().length < 2) {
      setError("Section title is too short.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await updateCourseSectionMB(sectionIdMB, {
        title: editingSectionTitle.trim(),
        description:
          editingSectionDescription.trim() || null,
      });

      cancelSectionEditMB();

      setMessage("Section updated successfully.");

      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleDeleteSectionMB(
    sectionMB: SectionContentMB,
  ) {
    if (!hasCoursePermissionMB("course.update")) {
      setError("You do not have permission to delete sections.");
      return;
    }

    if (sectionMB.lessons.length > 0) {
      setError(
        "Remove all lessons before deleting this section.",
      );
      return;
    }

    if (!window.confirm(`Delete section "${sectionMB.section.title}"?`)) {
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await deleteCourseSectionMB(sectionMB.section.id);

      if (
        selectedSectionId === String(sectionMB.section.id)
      ) {
        setSelectedSectionId("");
      }

      setMessage("Section deleted successfully.");

      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handlePublishSectionMB(
    sectionMB: CourseSectionMB,
  ) {
    if (!hasCoursePermissionMB("course.update")) {
      setError("You do not have permission to update sections.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await updateCourseSectionMB(sectionMB.id, {
        is_published: !sectionMB.is_published,
      });

      setMessage(
        sectionMB.is_published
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

  async function moveSectionMB(
    indexMB: number,
    directionMB: -1 | 1,
  ) {
    if (!hasCoursePermissionMB("course.update")) {
      setError("You do not have permission to reorder sections.");
      return;
    }

    const nextIndexMB = indexMB + directionMB;

    if (
      nextIndexMB < 0 ||
      nextIndexMB >= sections.length
    ) {
      return;
    }

    const reorderedSectionsMB = [...sections];

    const [movedSectionMB] =
      reorderedSectionsMB.splice(indexMB, 1);

    reorderedSectionsMB.splice(
      nextIndexMB,
      0,
      movedSectionMB,
    );

    setError("");
    setIsSubmitting(true);

    try {
      await reorderCourseSectionsMB(
        normalizedCourseIdMB,
        reorderedSectionsMB.map(
          (itemMB) => itemMB.section.id,
        ),
      );

      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  function updateLessonFieldMB(
    fieldMB: keyof LessonFormMB,
    valueMB: string | boolean,
  ) {
    setLessonForm((currentMB) => ({
      ...currentMB,
      [fieldMB]: valueMB,
    }));
  }

  function startLessonEditMB(lessonMB: LessonMB) {
    if (!hasCoursePermissionMB("lesson.update")) {
      setError("You do not have permission to edit lessons.");
      return;
    }

    setEditingLessonId(lessonMB.id);

    setLessonForm({
      title: lessonMB.title,
      description: lessonMB.description ?? "",
      content: lessonMB.content ?? "",
      content_type: lessonMB.content_type,
      video_url: lessonMB.video_url ?? "",
      duration_minutes: String(
        lessonMB.duration_minutes,
      ),
      is_preview: lessonMB.is_preview,
    });

    setError("");
    setMessage("");
  }

  function cancelLessonEditMB() {
    setEditingLessonId(null);
    setLessonForm(EMPTY_LESSON_FORM_MB);
  }

  function validateLessonFormMB(): boolean {
    if (lessonForm.title.trim().length < 2) {
      setError("Lesson title must contain at least 2 characters.");
      return false;
    }

    const durationMB = Number(lessonForm.duration_minutes);

    if (
      !Number.isInteger(durationMB) ||
      durationMB < 0
    ) {
      setError("Lesson duration must be a non-negative integer.");
      return false;
    }

    if (
      lessonForm.content_type !== "text" &&
      !lessonForm.video_url.trim()
    ) {
      setError("Video and external lessons require a URL.");
      return false;
    }

    return true;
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

    if (!validateLessonFormMB()) {
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await createLessonMB(Number(selectedSectionId), {
        title: lessonForm.title.trim(),
        description: lessonForm.description.trim() || null,
        content: lessonForm.content.trim() || null,
        content_type: lessonForm.content_type,
        video_url: lessonForm.video_url.trim() || null,
        duration_minutes: Number(
          lessonForm.duration_minutes,
        ),
        is_preview: lessonForm.is_preview,
      });

      setLessonForm(EMPTY_LESSON_FORM_MB);

      setMessage("Lesson created successfully.");

      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleSaveLessonMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!editingLessonId) {
      return;
    }

    if (!hasCoursePermissionMB("lesson.update")) {
      setError("You do not have permission to update lessons.");
      return;
    }

    if (!validateLessonFormMB()) {
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await updateLessonMB(editingLessonId, {
        title: lessonForm.title.trim(),
        description: lessonForm.description.trim() || null,
        content: lessonForm.content.trim() || null,
        content_type: lessonForm.content_type,
        video_url: lessonForm.video_url.trim() || null,
        duration_minutes: Number(
          lessonForm.duration_minutes,
        ),
        is_preview: lessonForm.is_preview,
      });

      cancelLessonEditMB();

      setMessage("Lesson updated successfully.");

      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleDeleteLessonMB(lessonMB: LessonMB) {
    if (!hasCoursePermissionMB("lesson.delete")) {
      setError("You do not have permission to delete lessons.");
      return;
    }

    if (!window.confirm(`Delete lesson "${lessonMB.title}"?`)) {
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await deleteLessonMB(lessonMB.id);

      if (editingLessonId === lessonMB.id) {
        cancelLessonEditMB();
      }

      setMessage("Lesson deleted successfully.");

      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handlePublishLessonMB(
    lessonMB: LessonMB,
    isPublishedMB: boolean,
  ) {
    if (!hasCoursePermissionMB("course.publish")) {
      setError("You do not have permission to publish lessons.");
      return;
    }

    const parentSectionMB = sections.find(
      (itemMB) =>
        itemMB.lessons.some(
          (lessonItemMB) =>
            lessonItemMB.lesson.id === lessonMB.id,
        ),
    );

    if (!parentSectionMB) {
      return;
    }

    if (
      !isPublishedMB &&
      !parentSectionMB.section.is_published
    ) {
      setError("Publish the section before publishing its lessons.");
      return;
    }

    if (
      lessonMB.content_type === "text" &&
      !lessonMB.content?.trim()
    ) {
      setError("Text lessons require lesson content.");
      return;
    }

    if (
      lessonMB.content_type !== "text" &&
      !lessonMB.video_url
    ) {
      setError("Video and external lessons require a URL.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      if (isPublishedMB) {
        await unpublishLessonMB(lessonMB.id);
      } else {
        await publishLessonMB(lessonMB.id);
      }

      setMessage(
        isPublishedMB
          ? "Lesson unpublished."
          : "Lesson published.",
      );

      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function moveLessonMB(
    sectionIdMB: number,
    indexMB: number,
    directionMB: -1 | 1,
  ) {
    if (!hasCoursePermissionMB("lesson.update")) {
      setError("You do not have permission to reorder lessons.");
      return;
    }

    const sectionIndexMB = sections.findIndex(
      (itemMB) => itemMB.section.id === sectionIdMB,
    );

    if (sectionIndexMB < 0) {
      return;
    }

    const currentSectionMB = sections[sectionIndexMB];

    const nextIndexMB = indexMB + directionMB;

    if (
      nextIndexMB < 0 ||
      nextIndexMB >= currentSectionMB.lessons.length
    ) {
      return;
    }

    const reorderedLessonsMB = [
      ...currentSectionMB.lessons,
    ];

    const [movedLessonMB] =
      reorderedLessonsMB.splice(indexMB, 1);

    reorderedLessonsMB.splice(
      nextIndexMB,
      0,
      movedLessonMB,
    );

    setError("");
    setIsSubmitting(true);

    try {
      await reorderLessonsMB(
        sectionIdMB,
        reorderedLessonsMB.map(
          (itemMB) => itemMB.lesson.id,
        ),
      );

      await loadContentMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleUploadMaterialMB(
    lessonIdMB: number,
    fileMB: File,
  ) {
    if (!hasCoursePermissionMB("file.upload")) {
      setError("You do not have permission to upload course materials.");
      return;
    }

    if (!fileMB) {
      return;
    }

    const extensionMB =
      fileMB.name.split(".").pop()?.toLowerCase() ?? "";

    if (!extensionMB) {
      setError("The selected file does not have a valid extension.");
      return;
    }

    setError("");
    setMessage("");
    setUploadingLessonId(lessonIdMB);

    try {
      const uploadedMB = await uploadLearningFileMB(fileMB);

      const materialMB = await createLessonMaterialMB(
        lessonIdMB,
        {
          title: fileMB.name,
          file_url: uploadedMB.file_url,
          file_type: uploadedMB.file.file_extension.replace(
            /^\./,
            "",
          ).toLowerCase(),
          file_size: uploadedMB.file.file_size,
        },
      );

      setSections((currentMB) =>
        currentMB.map((sectionMB) => ({
          ...sectionMB,
          lessons: sectionMB.lessons.map((lessonItemMB) =>
            lessonItemMB.lesson.id === lessonIdMB
              ? {
                  ...lessonItemMB,
                  materials: [
                    ...lessonItemMB.materials,
                    materialMB,
                  ],
                  materialsUnavailable: false,
                }
              : lessonItemMB,
          ),
        })),
      );

      setMessage("Learning material uploaded and attached.");
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setUploadingLessonId(null);
    }
  }

  async function handleDeleteMaterialMB(
    materialMB: LessonMaterialMB,
  ) {
    if (!hasCoursePermissionMB("file.delete")) {
      setError("You do not have permission to remove learning materials.");
      return;
    }

    if (!window.confirm(`Remove material "${materialMB.title}"?`)) {
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await deleteLessonMaterialMB(materialMB.id);

      setSections((currentMB) =>
        currentMB.map((sectionMB) => ({
          ...sectionMB,
          lessons: sectionMB.lessons.map((lessonItemMB) =>
            lessonItemMB.lesson.id === materialMB.lesson_id
              ? {
                  ...lessonItemMB,
                  materials: lessonItemMB.materials.filter(
                    (itemMB) => itemMB.id !== materialMB.id,
                  ),
                }
              : lessonItemMB,
          ),
        })),
      );

      setMessage("Learning material removed from the lesson.");
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) {
    return (
      <section className="instructor-page">
        <p>Loading course content...</p>
      </section>
    );
  }

  return (
    <section className="instructor-page">
      <header className="instructor-page-heading">
        <div>
          <span className="instructor-eyebrow">
            COURSE MANAGEMENT
          </span>

          <h1>Course content</h1>

          <p>
            Organize sections, lessons, and attached learning materials.
          </p>
        </div>

        <Link
          className="instructor-secondary-action"
          to="/instructor/courses"
        >
          Back to courses
        </Link>
      </header>

      {error && (
        <div className="instructor-alert" role="alert">
          <div>
            <strong>Action could not be completed.</strong>
            <p>{error}</p>
          </div>
        </div>
      )}

      {message && (
        <div
          className="instructor-success-message"
          role="status"
        >
          {message}
        </div>
      )}

      {hasCoursePermissionMB("course.update") && (
        <form
          className="instructor-form"
          onSubmit={handleCreateSectionMB}
        >
          <section className="instructor-form-section">
            <div className="instructor-form-section-heading">
              <span>01</span>

              <div>
                <h2>Create section</h2>
                <p>Add a new learning section to this course.</p>
              </div>
            </div>

            <div className="instructor-form-grid">
              <div className="instructor-form-field">
                <label htmlFor="new-section-title">
                  Section title
                </label>

                <input
                  id="new-section-title"
                  value={sectionTitle}
                  onChange={(event) =>
                    setSectionTitle(event.target.value)
                  }
                  minLength={2}
                  maxLength={200}
                  required
                />
              </div>

              <div className="instructor-form-field instructor-form-field-full">
                <label htmlFor="new-section-description">
                  Description
                </label>

                <textarea
                  id="new-section-description"
                  value={sectionDescription}
                  onChange={(event) =>
                    setSectionDescription(event.target.value)
                  }
                  rows={3}
                />
              </div>
            </div>

            <button
              className="instructor-primary-action"
              type="submit"
              disabled={isSubmitting}
            >
              Create section
            </button>
          </section>
        </form>
      )}

      {hasCoursePermissionMB("lesson.create") && (
        <form
          className="instructor-form"
          onSubmit={handleCreateLessonMB}
        >
          <section className="instructor-form-section">
            <div className="instructor-form-section-heading">
              <span>02</span>

              <div>
                <h2>Create lesson</h2>
                <p>
                  Add text, video, or external learning content.
                </p>
              </div>
            </div>

            <div className="instructor-form-grid">
              <div className="instructor-form-field instructor-form-field-full">
                <label htmlFor="lesson-section">
                  Section
                </label>

                <select
                  id="lesson-section"
                  value={selectedSectionId}
                  onChange={(event) =>
                    setSelectedSectionId(event.target.value)
                  }
                  required
                >
                  <option value="">Select section</option>

                  {sections.map((sectionMB) => (
                    <option
                      key={sectionMB.section.id}
                      value={sectionMB.section.id}
                    >
                      {sectionMB.section.title}
                    </option>
                  ))}
                </select>
              </div>

              <div className="instructor-form-field instructor-form-field-full">
                <label htmlFor="lesson-title">
                  Lesson title
                </label>

                <input
                  id="lesson-title"
                  value={lessonForm.title}
                  onChange={(event) =>
                    updateLessonFieldMB(
                      "title",
                      event.target.value,
                    )
                  }
                  minLength={2}
                  maxLength={200}
                  required
                />
              </div>

              <div className="instructor-form-field">
                <label htmlFor="lesson-content-type">
                  Content type
                </label>

                <select
                  id="lesson-content-type"
                  value={lessonForm.content_type}
                  onChange={(event) =>
                    updateLessonFieldMB(
                      "content_type",
                      event.target.value as
                        | "text"
                        | "video"
                        | "external",
                    )
                  }
                >
                  <option value="text">Text</option>
                  <option value="video">Video</option>
                  <option value="external">External</option>
                </select>
              </div>

              <div className="instructor-form-field">
                <label htmlFor="lesson-duration">
                  Duration in minutes
                </label>

                <input
                  id="lesson-duration"
                  type="number"
                  min="0"
                  step="1"
                  value={lessonForm.duration_minutes}
                  onChange={(event) =>
                    updateLessonFieldMB(
                      "duration_minutes",
                      event.target.value,
                    )
                  }
                />
              </div>

              <div className="instructor-form-field instructor-form-field-full">
                <label htmlFor="lesson-description">
                  Description
                </label>

                <textarea
                  id="lesson-description"
                  value={lessonForm.description}
                  onChange={(event) =>
                    updateLessonFieldMB(
                      "description",
                      event.target.value,
                    )
                  }
                  rows={2}
                />
              </div>

              <div className="instructor-form-field instructor-form-field-full">
                <label htmlFor="lesson-content">
                  Lesson content
                </label>

                <textarea
                  id="lesson-content"
                  value={lessonForm.content}
                  onChange={(event) =>
                    updateLessonFieldMB(
                      "content",
                      event.target.value,
                    )
                  }
                  rows={5}
                />
              </div>

              {lessonForm.content_type !== "text" && (
                <div className="instructor-form-field instructor-form-field-full">
                  <label htmlFor="lesson-video-url">
                    Video or external URL
                  </label>

                  <input
                    id="lesson-video-url"
                    type="url"
                    value={lessonForm.video_url}
                    onChange={(event) =>
                      updateLessonFieldMB(
                        "video_url",
                        event.target.value,
                      )
                    }
                    required
                  />
                </div>
              )}

              <div className="instructor-form-field">
                <label>
                  <input
                    type="checkbox"
                    checked={lessonForm.is_preview}
                    onChange={(event) =>
                      updateLessonFieldMB(
                        "is_preview",
                        event.target.checked,
                      )
                    }
                  />
                  Allow public preview
                </label>
              </div>
            </div>

            <button
              className="instructor-primary-action"
              type="submit"
              disabled={isSubmitting || !selectedSectionId}
            >
              Create lesson
            </button>
          </section>
        </form>
      )}

      <section className="instructor-content-section">
        <div className="instructor-section-heading">
          <div>
            <h2>Sections and lessons</h2>
            <p>
              Edit content, publication state, and learning order.
            </p>
          </div>
        </div>

        {sections.length === 0 ? (
          <div className="instructor-empty-state">
            <h3>No sections yet</h3>
            <p>Create a section to start organizing course content.</p>
          </div>
        ) : (
          <div className="data-list">
            {sections.map((sectionItemMB, sectionIndexMB) => {
              const sectionMB = sectionItemMB.section;

              return (
                <article
                  className="data-card"
                  key={sectionMB.id}
                >
                  {editingSectionId === sectionMB.id ? (
                    <form
                      className="data-form"
                      onSubmit={(event) =>
                        void handleSaveSectionMB(
                          event,
                          sectionMB.id,
                        )
                      }
                    >
                      <h3>Edit section</h3>

                      <label htmlFor={`section-title-${sectionMB.id}`}>
                        Title
                      </label>

                      <input
                        id={`section-title-${sectionMB.id}`}
                        value={editingSectionTitle}
                        onChange={(event) =>
                          setEditingSectionTitle(
                            event.target.value,
                          )
                        }
                        minLength={2}
                        maxLength={200}
                        required
                      />

                      <label
                        htmlFor={`section-description-${sectionMB.id}`}
                      >
                        Description
                      </label>

                      <textarea
                        id={`section-description-${sectionMB.id}`}
                        value={editingSectionDescription}
                        onChange={(event) =>
                          setEditingSectionDescription(
                            event.target.value,
                          )
                        }
                      />

                      <div className="form-actions">
                        <button
                          type="submit"
                          disabled={isSubmitting}
                        >
                          Save section
                        </button>

                        <button
                          type="button"
                          disabled={isSubmitting}
                          onClick={cancelSectionEditMB}
                        >
                          Cancel
                        </button>
                      </div>
                    </form>
                  ) : (
                    <>
                      <div className="instructor-section-heading">
                        <div>
                          <span className="instructor-eyebrow">
                            SECTION {sectionMB.position}
                          </span>

                          <h3>{sectionMB.title}</h3>

                          <p>
                            {sectionMB.description ??
                              "No section description"}
                          </p>
                        </div>

                        <span
                          className={`instructor-status ${
                            sectionMB.is_published
                              ? "instructor-status-published"
                              : "instructor-status-draft"
                          }`}
                        >
                          {sectionMB.is_published
                            ? "Published"
                            : "Draft"}
                        </span>
                      </div>

                      {hasCoursePermissionMB("course.update") && (
                        <div className="form-actions">
                          <button
                            type="button"
                            disabled={
                              isSubmitting || sectionIndexMB === 0
                            }
                            onClick={() =>
                              void moveSectionMB(
                                sectionIndexMB,
                                -1,
                              )
                            }
                          >
                            Move up
                          </button>

                          <button
                            type="button"
                            disabled={
                              isSubmitting ||
                              sectionIndexMB === sections.length - 1
                            }
                            onClick={() =>
                              void moveSectionMB(
                                sectionIndexMB,
                                1,
                              )
                            }
                          >
                            Move down
                          </button>

                          <button
                            type="button"
                            disabled={isSubmitting}
                            onClick={() =>
                              startSectionEditMB(sectionMB)
                            }
                          >
                            Edit section
                          </button>

                          <button
                            type="button"
                            disabled={isSubmitting}
                            onClick={() =>
                              void handlePublishSectionMB(sectionMB)
                            }
                          >
                            {sectionMB.is_published
                              ? "Unpublish section"
                              : "Publish section"}
                          </button>

                          <button
                            type="button"
                            disabled={
                              isSubmitting ||
                              sectionItemMB.lessons.length > 0
                            }
                            onClick={() =>
                              void handleDeleteSectionMB(
                                sectionItemMB,
                              )
                            }
                          >
                            Delete section
                          </button>
                        </div>
                      )}
                    </>
                  )}

                  <div className="instructor-content-section">
                    <h4>Lessons</h4>

                    {sectionItemMB.lessons.length === 0 ? (
                      <p>No lessons in this section.</p>
                    ) : (
                      <div className="data-list">
                        {sectionItemMB.lessons.map(
                          (lessonItemMB, lessonIndexMB) => {
                            const lessonMB = lessonItemMB.lesson;

                            return (
                              <article
                                className="data-card"
                                key={lessonMB.id}
                              >
                                {editingLessonId === lessonMB.id ? (
                                  <form
                                    className="data-form"
                                    onSubmit={handleSaveLessonMB}
                                  >
                                    <h4>Edit lesson</h4>

                                    <label
                                      htmlFor={`edit-lesson-title-${lessonMB.id}`}
                                    >
                                      Title
                                    </label>

                                    <input
                                      id={`edit-lesson-title-${lessonMB.id}`}
                                      value={lessonForm.title}
                                      onChange={(event) =>
                                        updateLessonFieldMB(
                                          "title",
                                          event.target.value,
                                        )
                                      }
                                      minLength={2}
                                      maxLength={200}
                                      required
                                    />

                                    <label
                                      htmlFor={`edit-lesson-description-${lessonMB.id}`}
                                    >
                                      Description
                                    </label>

                                    <textarea
                                      id={`edit-lesson-description-${lessonMB.id}`}
                                      value={lessonForm.description}
                                      onChange={(event) =>
                                        updateLessonFieldMB(
                                          "description",
                                          event.target.value,
                                        )
                                      }
                                    />

                                    <label
                                      htmlFor={`edit-lesson-content-${lessonMB.id}`}
                                    >
                                      Content
                                    </label>

                                    <textarea
                                      id={`edit-lesson-content-${lessonMB.id}`}
                                      value={lessonForm.content}
                                      onChange={(event) =>
                                        updateLessonFieldMB(
                                          "content",
                                          event.target.value,
                                        )
                                      }
                                      rows={4}
                                    />

                                    <label
                                      htmlFor={`edit-lesson-type-${lessonMB.id}`}
                                    >
                                      Content type
                                    </label>

                                    <select
                                      id={`edit-lesson-type-${lessonMB.id}`}
                                      value={lessonForm.content_type}
                                      onChange={(event) =>
                                        updateLessonFieldMB(
                                          "content_type",
                                          event.target.value as
                                            | "text"
                                            | "video"
                                            | "external",
                                        )
                                      }
                                    >
                                      <option value="text">Text</option>
                                      <option value="video">Video</option>
                                      <option value="external">
                                        External
                                      </option>
                                    </select>

                                    {lessonForm.content_type !== "text" && (
                                      <>
                                        <label
                                          htmlFor={`edit-lesson-url-${lessonMB.id}`}
                                        >
                                          Video or external URL
                                        </label>

                                        <input
                                          id={`edit-lesson-url-${lessonMB.id}`}
                                          type="url"
                                          value={lessonForm.video_url}
                                          onChange={(event) =>
                                            updateLessonFieldMB(
                                              "video_url",
                                              event.target.value,
                                            )
                                          }
                                          required
                                        />
                                      </>
                                    )}

                                    <label
                                      htmlFor={`edit-lesson-duration-${lessonMB.id}`}
                                    >
                                      Duration in minutes
                                    </label>

                                    <input
                                      id={`edit-lesson-duration-${lessonMB.id}`}
                                      type="number"
                                      min="0"
                                      step="1"
                                      value={lessonForm.duration_minutes}
                                      onChange={(event) =>
                                        updateLessonFieldMB(
                                          "duration_minutes",
                                          event.target.value,
                                        )
                                      }
                                    />

                                    <label>
                                      <input
                                        type="checkbox"
                                        checked={lessonForm.is_preview}
                                        onChange={(event) =>
                                          updateLessonFieldMB(
                                            "is_preview",
                                            event.target.checked,
                                          )
                                        }
                                      />
                                      Allow preview
                                    </label>

                                    <div className="form-actions">
                                      <button
                                        type="submit"
                                        disabled={isSubmitting}
                                      >
                                        Save lesson
                                      </button>

                                      <button
                                        type="button"
                                        disabled={isSubmitting}
                                        onClick={cancelLessonEditMB}
                                      >
                                        Cancel
                                      </button>
                                    </div>
                                  </form>
                                ) : (
                                  <>
                                    <div className="instructor-section-heading">
                                      <div>
                                        <strong>
                                          {lessonMB.position}. {lessonMB.title}
                                        </strong>

                                        <p>
                                          {lessonMB.content_type} ·{" "}
                                          {lessonMB.duration_minutes} minutes
                                        </p>
                                      </div>

                                      <span
                                        className={`instructor-status ${
                                          lessonMB.is_published
                                            ? "instructor-status-published"
                                            : "instructor-status-draft"
                                        }`}
                                      >
                                        {lessonMB.is_published
                                          ? "Published"
                                          : "Draft"}
                                      </span>
                                    </div>

                                    {hasCoursePermissionMB("lesson.update") && (
                                      <div className="form-actions">
                                        <button
                                          type="button"
                                          disabled={
                                            isSubmitting ||
                                            lessonIndexMB === 0
                                          }
                                          onClick={() =>
                                            void moveLessonMB(
                                              sectionMB.id,
                                              lessonIndexMB,
                                              -1,
                                            )
                                          }
                                        >
                                          Move up
                                        </button>

                                        <button
                                          type="button"
                                          disabled={
                                            isSubmitting ||
                                            lessonIndexMB ===
                                              sectionItemMB.lessons.length - 1
                                          }
                                          onClick={() =>
                                            void moveLessonMB(
                                              sectionMB.id,
                                              lessonIndexMB,
                                              1,
                                            )
                                          }
                                        >
                                          Move down
                                        </button>

                                        <button
                                          type="button"
                                          disabled={isSubmitting}
                                          onClick={() =>
                                            startLessonEditMB(lessonMB)
                                          }
                                        >
                                          Edit lesson
                                        </button>
                                      </div>
                                    )}

                                    {hasCoursePermissionMB("course.publish") && (
                                      <button
                                        type="button"
                                        disabled={isSubmitting}
                                        onClick={() =>
                                          void handlePublishLessonMB(
                                            lessonMB,
                                            lessonMB.is_published,
                                          )
                                        }
                                      >
                                        {lessonMB.is_published
                                          ? "Unpublish lesson"
                                          : "Publish lesson"}
                                      </button>
                                    )}

                                    {hasCoursePermissionMB("lesson.delete") && (
                                      <button
                                        type="button"
                                        disabled={isSubmitting}
                                        onClick={() =>
                                          void handleDeleteLessonMB(
                                            lessonMB,
                                          )
                                        }
                                      >
                                        Delete lesson
                                      </button>
                                    )}
                                  </>
                                )}

                                <section className="instructor-content-section">
                                  <h5>Learning materials</h5>

                                  {lessonItemMB.materialsUnavailable && (
                                    <p>
                                      Existing materials may not be listed
                                      while the lesson or section is unpublished.
                                      This is a current backend access restriction.
                                    </p>
                                  )}

                                  {lessonItemMB.materials.length === 0 ? (
                                    <p>
                                      No accessible materials were returned.
                                    </p>
                                  ) : (
                                    <div className="data-list">
                                      {lessonItemMB.materials.map(
                                        (materialMB) => (
                                          <article
                                            className="data-card"
                                            key={materialMB.id}
                                          >
                                            <strong>
                                              {materialMB.title}
                                            </strong>

                                            <p>
                                              {materialMB.file_type} ·{" "}
                                              {(
                                                materialMB.file_size / 1024
                                              ).toFixed(1)}{" "}
                                              KB
                                            </p>

                                            {hasCoursePermissionMB(
                                              "file.delete",
                                            ) && (
                                              <button
                                                type="button"
                                                disabled={isSubmitting}
                                                onClick={() =>
                                                  void handleDeleteMaterialMB(
                                                    materialMB,
                                                  )
                                                }
                                              >
                                                Remove material
                                              </button>
                                            )}
                                          </article>
                                        ),
                                      )}
                                    </div>
                                  )}

                                  {hasCoursePermissionMB("file.upload") && (
                                    <div className="instructor-form-field">
                                      <label
                                        htmlFor={`upload-material-${lessonMB.id}`}
                                      >
                                        Upload material
                                      </label>

                                      <input
                                        id={`upload-material-${lessonMB.id}`}
                                        type="file"
                                        disabled={
                                          uploadingLessonId === lessonMB.id
                                        }
                                        onChange={(event) => {
                                          const fileMB =
                                            event.target.files?.[0];

                                          if (fileMB) {
                                            void handleUploadMaterialMB(
                                              lessonMB.id,
                                              fileMB,
                                            );
                                          }

                                          event.currentTarget.value = "";
                                        }}
                                      />

                                      {uploadingLessonId === lessonMB.id && (
                                        <p>Uploading and attaching file...</p>
                                      )}
                                    </div>
                                  )}
                                </section>
                              </article>
                            );
                          },
                        )}
                      </div>
                    )}
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </section>
    </section>
  );
}