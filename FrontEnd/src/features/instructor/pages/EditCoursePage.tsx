
import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Link, useParams } from "react-router-dom";

import type { CourseMB } from "../../courses/types/courseTypes";

import {
  getCurrentUserPermissionsMB,
} from "../../auth/api/authApi";

import {
  archiveInstructorCourseMB,
  getInstructorCourseMB,
  publishInstructorCourseMB,
  unpublishInstructorCourseMB,
  updateInstructorCourseMB,
} from "../api/instructorApi";

import { handleApiErrorMB } from "../../../lib/axios";

import "../instructor.css";

type EditCourseFormMB = {
  title: string;
  description: string;
  short_description: string;
  thumbnail_url: string;
  level: "beginner" | "intermediate" | "advanced" | "all_levels";
  language: string;
  price: string;
  is_free: boolean;
  visibility: "public" | "unlisted" | "private";
};

export default function EditCoursePageMB() {
  const { courseId } = useParams<{ courseId: string }>();

  const [course, setCourse] = useState<CourseMB | null>(null);
  const [coursePermissions, setCoursePermissions] = useState<string[]>([]);

  const [formData, setFormData] = useState<EditCourseFormMB>({
    title: "",
    description: "",
    short_description: "",
    thumbnail_url: "",
    level: "all_levels",
    language: "ar",
    price: "0",
    is_free: true,
    visibility: "private",
  });

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const canPublishCourseMB =
    coursePermissions.includes("course.publish");

  const canArchiveCourseMB =
    coursePermissions.includes("course.archive");

  const loadCourseMB = useCallback(async () => {
    if (!courseId) {
      setError("Course ID is missing.");
      setIsLoading(false);
      return;
    }

    const normalizedCourseIdMB = Number(courseId);

    if (
      !Number.isInteger(normalizedCourseIdMB) ||
      normalizedCourseIdMB <= 0
    ) {
      setError("Invalid course ID.");
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    setError("");

    try {
      const [courseResultMB, permissionItemsMB] = await Promise.all([
        getInstructorCourseMB(normalizedCourseIdMB),
        getCurrentUserPermissionsMB("course", normalizedCourseIdMB),
      ]);

      setCourse(courseResultMB);

      setCoursePermissions(
        permissionItemsMB.map((permission) => permission.code),
      );

      setFormData({
        title: courseResultMB.title,
        description: courseResultMB.description,
        short_description: courseResultMB.short_description ?? "",
        thumbnail_url: courseResultMB.thumbnail_url ?? "",
        level: courseResultMB.level,
        language: courseResultMB.language,
        price: String(courseResultMB.price),
        is_free: courseResultMB.is_free,
        visibility: courseResultMB.visibility,
      });
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }, [courseId]);

  useEffect(() => {
    void loadCourseMB();
  }, [loadCourseMB]);

  function updateFieldMB<K extends keyof EditCourseFormMB>(
    field: K,
    value: EditCourseFormMB[K],
  ) {
    setFormData((current) => ({
      ...current,
      [field]: value,
    }));
  }

  async function handleSaveMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!courseId || !course) {
      return;
    }

    setError("");
    setMessage("");

    const isPublishedCourseMB = course.status === "published";
    const priceMB = Number(formData.price);

    if (!isPublishedCourseMB) {
      if (!Number.isFinite(priceMB) || priceMB < 0) {
        setError("Enter a valid course price.");
        return;
      }

      if (formData.is_free && priceMB !== 0) {
        setError("Free courses must have a zero price.");
        return;
      }

      if (!formData.is_free && priceMB <= 0) {
        setError("Paid courses must have a price greater than zero.");
        return;
      }
    }

    if (!formData.short_description.trim() &&
        formData.short_description.length > 500) {
      setError("Short description cannot exceed 500 characters.");
      return;
    }

    setIsSubmitting(true);

    try {
      const updateDataMB = isPublishedCourseMB
        ? {
            short_description:
              formData.short_description.trim() || null,
            thumbnail_url:
              formData.thumbnail_url.trim() || null,
            visibility: formData.visibility,
          }
        : {
            title: formData.title.trim(),
            description: formData.description.trim(),
            short_description:
              formData.short_description.trim() || null,
            thumbnail_url:
              formData.thumbnail_url.trim() || null,
            level: formData.level,
            language: formData.language.trim(),
            price: priceMB,
            is_free: formData.is_free,
            visibility: formData.visibility,
          };

      const updatedCourseMB = await updateInstructorCourseMB(
        Number(courseId),
        updateDataMB,
      );

      setCourse(updatedCourseMB);
      setMessage("Course information has been updated.");
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleCourseActionMB(
    actionMB: () => Promise<unknown>,
    successMessageMB: string,
  ) {
    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await actionMB();
      await loadCourseMB();
      setMessage(successMessageMB);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) {
    return (
      <section className="instructor-page">
        <div className="instructor-page-heading">
          <div>
            <span className="instructor-eyebrow">
              COURSE MANAGEMENT
            </span>
            <h1>Edit course</h1>
            <p>Loading course information...</p>
          </div>
        </div>
        <div className="instructor-form-skeleton" aria-busy="true">
          <span />
          <span />
          <span />
        </div>
      </section>
    );
  }

  if (!course) {
    return (
      <section className="instructor-page">
        <div className="instructor-alert" role="alert">
          <div>
            <strong>Course information is unavailable.</strong>
            <p>{error || "Course not found."}</p>
          </div>
        </div>
        <Link
          className="instructor-secondary-action"
          to="/instructor/courses"
        >
          Back to my courses
        </Link>
      </section>
    );
  }

  const isPublishedCourseMB = course.status === "published";
  const isArchivedCourseMB = course.status === "archived";

  if (isArchivedCourseMB) {
    return (
      <section className="instructor-page">
        <header className="instructor-page-heading">
          <div>
            <span className="instructor-eyebrow">
              COURSE MANAGEMENT
            </span>
            <h1>{course.title}</h1>
            <p>Course details and current status.</p>
          </div>
          <span className="instructor-status instructor-status-archived">
            Archived
          </span>
        </header>

        <div className="instructor-empty-state">
          <h2>This course is archived</h2>
          <p>
            Archived courses cannot be edited through this page.
          </p>
          <Link
            className="instructor-secondary-action"
            to="/instructor/courses"
          >
            Back to my courses
          </Link>
        </div>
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
          <h1>Edit course</h1>
          <p>
            Update course information and manage its publication
            status.
          </p>
        </div>

        <span
          className={`instructor-status instructor-status-${course.status}`}
        >
          {course.status}
        </span>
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
        <div className="instructor-success-message" role="status">
          {message}
        </div>
      )}

      <form
        className="instructor-form"
        onSubmit={handleSaveMB}
      >
        <section className="instructor-form-section">
          <div className="instructor-form-section-heading">
            <span>01</span>
            <div>
              <h2>Course information</h2>
              <p>
                {isPublishedCourseMB
                  ? "Some core information is locked after publication."
                  : "Edit the main information shown to students."}
              </p>
            </div>
          </div>

          {isPublishedCourseMB && (
            <div className="instructor-readonly-summary">
              <div>
                <span>Course title</span>
                <strong>{course.title}</strong>
              </div>
              <div>
                <span>Course description</span>
                <p>{course.description}</p>
              </div>
              <div>
                <span>Course level</span>
                <strong>{course.level}</strong>
              </div>
              <div>
                <span>Language</span>
                <strong>{course.language}</strong>
              </div>
              <div>
                <span>Pricing</span>
                <strong>
                  {course.is_free ? "Free" : course.price}
                </strong>
              </div>
            </div>
          )}

          {!isPublishedCourseMB && (
            <div className="instructor-form-grid">
              <div className="instructor-form-field instructor-form-field-full">
                <label htmlFor="edit-course-title">
                  Course title <span aria-hidden="true">*</span>
                </label>
                <input
                  id="edit-course-title"
                  value={formData.title}
                  onChange={(event) =>
                    updateFieldMB("title", event.target.value)
                  }
                  minLength={3}
                  maxLength={200}
                  required
                />
              </div>

              <div className="instructor-form-field instructor-form-field-full">
                <label htmlFor="edit-course-description">
                  Full description <span aria-hidden="true">*</span>
                </label>
                <textarea
                  id="edit-course-description"
                  value={formData.description}
                  onChange={(event) =>
                    updateFieldMB("description", event.target.value)
                  }
                  minLength={10}
                  rows={6}
                  required
                />
              </div>

              <div className="instructor-form-field">
                <label htmlFor="edit-course-level">
                  Course level
                </label>
                <select
                  id="edit-course-level"
                  value={formData.level}
                  onChange={(event) =>
                    updateFieldMB(
                      "level",
                      event.target.value as EditCourseFormMB["level"],
                    )
                  }
                >
                  <option value="all_levels">All levels</option>
                  <option value="beginner">Beginner</option>
                  <option value="intermediate">Intermediate</option>
                  <option value="advanced">Advanced</option>
                </select>
              </div>

              <div className="instructor-form-field">
                <label htmlFor="edit-course-language">
                  Language
                </label>
                <input
                  id="edit-course-language"
                  value={formData.language}
                  onChange={(event) =>
                    updateFieldMB("language", event.target.value)
                  }
                  minLength={2}
                  maxLength={10}
                  required
                />
              </div>

              <div className="instructor-form-field">
                <label className="instructor-checkbox-card">
                  <input
                    type="checkbox"
                    checked={formData.is_free}
                    onChange={(event) => {
                      const isFreeMB = event.target.checked;

                      setFormData((current) => ({
                        ...current,
                        is_free: isFreeMB,
                        price: isFreeMB
                          ? "0"
                          : current.price === "0"
                            ? ""
                            : current.price,
                      }));
                    }}
                  />
                  <span>
                    <strong>Free course</strong>
                    <small>Set the course price to zero.</small>
                  </span>
                </label>
              </div>

              <div className="instructor-form-field">
                <label htmlFor="edit-course-price">
                  Course price
                </label>
                <input
                  id="edit-course-price"
                  type="number"
                  min="0"
                  step="0.01"
                  disabled={formData.is_free}
                  value={formData.price}
                  onChange={(event) =>
                    updateFieldMB("price", event.target.value)
                  }
                  required={!formData.is_free}
                />
              </div>
            </div>
          )}
        </section>

        <section className="instructor-form-section">
          <div className="instructor-form-section-heading">
            <span>02</span>
            <div>
              <h2>Presentation and visibility</h2>
              <p>
                Manage the course summary, thumbnail, and visibility.
              </p>
            </div>
          </div>

          <div className="instructor-form-grid">
            <div className="instructor-form-field instructor-form-field-full">
              <label htmlFor="edit-course-short-description">
                Short description
              </label>
              <textarea
                id="edit-course-short-description"
                value={formData.short_description}
                onChange={(event) =>
                  updateFieldMB(
                    "short_description",
                    event.target.value,
                  )
                }
                maxLength={500}
                rows={3}
              />
            </div>

            <div className="instructor-form-field instructor-form-field-full">
              <label htmlFor="edit-course-thumbnail">
                Thumbnail URL
              </label>
              <input
                id="edit-course-thumbnail"
                type="url"
                value={formData.thumbnail_url}
                onChange={(event) =>
                  updateFieldMB("thumbnail_url", event.target.value)
                }
              />
            </div>

            <div className="instructor-form-field">
              <label htmlFor="edit-course-visibility">
                Visibility
              </label>
              <select
                id="edit-course-visibility"
                value={formData.visibility}
                onChange={(event) =>
                  updateFieldMB(
                    "visibility",
                    event.target.value as EditCourseFormMB["visibility"],
                  )
                }
              >
                <option value="private">Private</option>
                <option value="unlisted">Unlisted</option>
                <option value="public">Public</option>
              </select>
            </div>
          </div>
        </section>

        <footer className="instructor-form-footer">
          <Link
            className="instructor-secondary-action"
            to="/instructor/courses"
          >
            Back to courses
          </Link>

          <button
            className="instructor-primary-action"
            type="submit"
            disabled={isSubmitting}
            aria-busy={isSubmitting}
          >
            {isSubmitting ? "Saving changes..." : "Save changes"}
          </button>
        </footer>
      </form>

      <section className="instructor-form-section instructor-course-lifecycle">
        <div className="instructor-form-section-heading">
          <span>03</span>
          <div>
            <h2>Course publication</h2>
            <p>
              Manage the publication state using your available
              permissions.
            </p>
          </div>
        </div>

        <div className="instructor-lifecycle-status">
          <div>
            <span>Current status</span>
            <strong>{course.status}</strong>
          </div>
          <p>
            Publication actions depend on the permissions assigned
            to your account.
          </p>
        </div>

        <div className="instructor-lifecycle-actions">
          {canPublishCourseMB && course.status === "draft" && (
            <button
              className="instructor-primary-action"
              type="button"
              disabled={isSubmitting}
              onClick={() =>
                void handleCourseActionMB(
                  () => publishInstructorCourseMB(course.id),
                  "Course published successfully.",
                )
              }
            >
              Publish course
            </button>
          )}

          {canPublishCourseMB && course.status === "published" && (
            <button
              className="instructor-secondary-action"
              type="button"
              disabled={isSubmitting}
              onClick={() =>
                void handleCourseActionMB(
                  () => unpublishInstructorCourseMB(course.id),
                  "Course unpublished successfully.",
                )
              }
            >
              Unpublish course
            </button>
          )}

          {canArchiveCourseMB && (
            <button
              className="instructor-danger-action"
              type="button"
              disabled={isSubmitting}
              onClick={() =>
                void handleCourseActionMB(
                  () => archiveInstructorCourseMB(course.id),
                  "Course archived successfully.",
                )
              }
            >
              Archive course
            </button>
          )}

          <Link
            className="instructor-secondary-action"
            to={`/instructor/courses/${course.id}/content`}
          >
            Manage course content
          </Link>
        </div>
      </section>
    </section>
  );
}
