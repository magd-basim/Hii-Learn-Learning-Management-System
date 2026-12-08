
import { useEffect, useState, type FormEvent } from "react";
import { useNavigate, useParams } from "react-router-dom";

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

export default function EditCoursePageMB() {
  const { courseId } = useParams<{ courseId: string }>();

  const navigate = useNavigate();

  const [course, setCourse] = useState<CourseMB | null>(null);

  const [coursePermissions, setCoursePermissions] = useState<string[]>([]);

  const [formData, setFormData] = useState({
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

  async function loadCourseMB() {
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
        result,
        permissionItems,
      ] = await Promise.all([
        getInstructorCourseMB(normalizedCourseId),
        getCurrentUserPermissionsMB(
          "course",
          normalizedCourseId,
        ),
      ]);

      setCourse(result);

      setCoursePermissions(
        permissionItems.map((item) => item.code),
      );

      setFormData({
        title: result.title,
        description: result.description,
        short_description: result.short_description ?? "",
        thumbnail_url: result.thumbnail_url ?? "",
        level: result.level,
        language: result.language,
        price: String(result.price),
        is_free: result.is_free,
        visibility: result.visibility,
      });
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadCourseMB();
  }, [courseId]);

  function updateFieldMB(
    field: keyof typeof formData,
    value: string | boolean,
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

    if (!courseId || !course) return;

    setError("");
    setMessage("");

    const isPublishedCourse = course.status === "published";

    const price = Number(formData.price);

    if (!isPublishedCourse) {
      if (!Number.isFinite(price) || price < 0) {
        setError("Enter a valid course price.");
        return;
      }

      if (formData.is_free && price !== 0) {
        setError("Free courses must have a zero price.");
        return;
      }

      if (!formData.is_free && price <= 0) {
        setError("Paid courses must have a price greater than zero.");
        return;
      }
    }

    setIsSubmitting(true);

    try {
      const updateData = isPublishedCourse
        ? {
            short_description:
              formData.short_description || null,
            thumbnail_url:
              formData.thumbnail_url || null,
            visibility: formData.visibility as
              | "public"
              | "unlisted"
              | "private",
          }
        : {
            title: formData.title.trim(),
            description: formData.description.trim(),
            short_description:
              formData.short_description || null,
            thumbnail_url:
              formData.thumbnail_url || null,
            level: formData.level as
              | "beginner"
              | "intermediate"
              | "advanced"
              | "all_levels",
            language: formData.language,
            price,
            is_free: formData.is_free,
            visibility: formData.visibility as
              | "public"
              | "unlisted"
              | "private",
          };

      const updatedCourse = await updateInstructorCourseMB(
        Number(courseId),
        updateData,
      );

      setCourse(updatedCourse);

      setMessage("Course updated successfully.");
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleCourseActionMB(
    action: () => Promise<unknown>,
    successMessage: string,
  ) {
    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await action();

      setMessage(successMessage);

      await loadCourseMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) {
    return <p>Loading course...</p>;
  }

  if (!course) {
    return (
      <p className="form-error">
        {error || "Course not found."}
      </p>
    );
  }

  if (course.status === "archived") {
    return (
      <section className="page-section">
        <h1>Edit Course</h1>

        <p className="form-error">
          Archived courses cannot be edited.
        </p>

        <p>Course: {course.title}</p>
        <p>Status: {course.status}</p>
      </section>
    );
  }

  const isPublishedCourse = course.status === "published";

  return (
    <section className="page-section">
      <h1>Edit Course</h1>

      <p>Current status: {course.status}</p>

      {error && <p className="form-error">{error}</p>}
      {message && <p className="form-success">{message}</p>}

      <form className="data-form" onSubmit={handleSaveMB}>
        {isPublishedCourse ? (
          <>
            <h2>Published course information</h2>

            <p>
              Title: {course.title}
            </p>

            <p>
              Description: {course.description}
            </p>

            <p>
              Price: {course.is_free ? "Free" : course.price}
            </p>
          </>
        ) : (
          <>
            <label>Title</label>

            <input
              value={formData.title}
              onChange={(event) =>
                updateFieldMB("title", event.target.value)
              }
              minLength={3}
              maxLength={200}
              required
            />

            <label>Description</label>

            <textarea
              value={formData.description}
              onChange={(event) =>
                updateFieldMB("description", event.target.value)
              }
              minLength={10}
              required
            />

            <label>Level</label>

            <select
              value={formData.level}
              onChange={(event) =>
                updateFieldMB("level", event.target.value)
              }
            >
              <option value="all_levels">All levels</option>
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </select>

            <label>Language</label>

            <input
              value={formData.language}
              onChange={(event) =>
                updateFieldMB("language", event.target.value)
              }
              minLength={2}
              maxLength={10}
              required
            />

            <label>
              <input
                type="checkbox"
                checked={formData.is_free}
                onChange={(event) =>
                  updateFieldMB("is_free", event.target.checked)
                }
              />
              Free course
            </label>

            <label>Price</label>

            <input
              type="number"
              min="0"
              step="0.01"
              disabled={formData.is_free}
              value={formData.price}
              onChange={(event) =>
                updateFieldMB("price", event.target.value)
              }
            />
          </>
        )}

        <label>Short description</label>

        <textarea
          value={formData.short_description}
          onChange={(event) =>
            updateFieldMB("short_description", event.target.value)
          }
          maxLength={500}
        />

        <label>Thumbnail URL</label>

        <input
          type="url"
          value={formData.thumbnail_url}
          onChange={(event) =>
            updateFieldMB("thumbnail_url", event.target.value)
          }
        />

        <label>Visibility</label>

        <select
          value={formData.visibility}
          onChange={(event) =>
            updateFieldMB("visibility", event.target.value)
          }
        >
          <option value="private">Private</option>
          <option value="unlisted">Unlisted</option>
          <option value="public">Public</option>
        </select>

        <button type="submit" disabled={isSubmitting}>
          Save changes
        </button>
      </form>

      <div className="form-actions">
        {canPublishCourseMB &&
          course.status === "draft" && (
            <button
              type="button"
              disabled={isSubmitting}
              onClick={() =>
                void handleCourseActionMB(
                  () => publishInstructorCourseMB(course.id),
                  "Course published.",
                )
              }
            >
              Publish course
            </button>
          )}

        {canPublishCourseMB &&
          course.status === "published" && (
            <button
              type="button"
              disabled={isSubmitting}
              onClick={() =>
                void handleCourseActionMB(
                  () => unpublishInstructorCourseMB(course.id),
                  "Course unpublished.",
                )
              }
            >
              Unpublish course
            </button>
          )}

        {canArchiveCourseMB && (
          <button
            type="button"
            disabled={isSubmitting}
            onClick={() =>
              void handleCourseActionMB(
                () => archiveInstructorCourseMB(course.id),
                "Course archived.",
              )
            }
          >
            Archive course
          </button>
        )}

        <button
          type="button"
          disabled={isSubmitting}
          onClick={() =>
            navigate(`/instructor/courses/${course.id}/content`)
          }
        >
          Manage course content
        </button>
      </div>
    </section>
  );
}
