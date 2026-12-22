import {
  useEffect,
  useState,
  type FormEvent,
} from "react";

import "../instructor.css";

import { Link, useParams } from "react-router-dom";

import type {
  AnnouncementMB,
} from "../../student/types/studentTypes";

import {
  createCourseAnnouncementMB,
  deleteCourseAnnouncementMB,
  getCourseAnnouncementsMB,
  publishCourseAnnouncementMB,
  updateCourseAnnouncementMB,
} from "../api/instructorApi";

import {
  getCurrentUserPermissionsMB,
} from "../../auth/api/authApi";

import { handleApiErrorMB } from "../../../lib/axios";

export default function CourseAnnouncementsPageMB() {
  const { courseId } = useParams<{ courseId: string }>();

  const normalizedCourseId = Number(courseId);

  const [announcements, setAnnouncements] =
    useState<AnnouncementMB[]>([]);

  const [permissions, setPermissions] = useState<string[]>([]);

  const [editingId, setEditingId] =
    useState<number | null>(null);

  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const canCreateMB = permissions.includes(
    "announcement.create",
  );

  const canUpdateMB = permissions.includes(
    "announcement.update",
  );

  const canDeleteMB = permissions.includes(
    "announcement.delete",
  );

  const canPublishMB = permissions.includes(
    "announcement.publish",
  );

  async function loadAnnouncementsMB() {
    if (
      !courseId ||
      !Number.isInteger(normalizedCourseId) ||
      normalizedCourseId <= 0
    ) {
      setError("Invalid course ID.");
      setAnnouncements([]);
      setPermissions([]);
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    setError("");

    try {
      const [
        announcementResponse,
        permissionResponse,
      ] = await Promise.all([
        getCourseAnnouncementsMB(
          normalizedCourseId,
          1,
          100,
        ),
        getCurrentUserPermissionsMB(
          "course",
          normalizedCourseId,
        ),
      ]);

      setAnnouncements(announcementResponse.items);

      setPermissions(
        permissionResponse.map(
          (permission) => permission.code,
        ),
      );
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadAnnouncementsMB();
  }, [courseId]);

  function resetFormMB() {
    setEditingId(null);
    setTitle("");
    setContent("");
  }

  function handleEditMB(
    announcement: AnnouncementMB,
  ) {
    if (!canUpdateMB) {
      setError(
        "You cannot update announcements in this course.",
      );
      return;
    }

    setEditingId(announcement.id);
    setTitle(announcement.title);
    setContent(announcement.content);

    setError("");
    setMessage("");
  }

  async function handleSaveMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (isSubmitting) {
      return;
    }

    if (editingId === null && !canCreateMB) {
      setError(
        "You cannot create announcements in this course.",
      );
      return;
    }

    if (editingId !== null && !canUpdateMB) {
      setError(
        "You cannot update announcements in this course.",
      );
      return;
    }

    const normalizedTitle = title.trim();
    const normalizedContent = content.trim();

    if (
      normalizedTitle.length < 3 ||
      normalizedContent.length < 5
    ) {
      setError("Title or content is too short.");
      return;
    }

    setIsSubmitting(true);
    setError("");
    setMessage("");

    try {
      if (editingId !== null) {
        await updateCourseAnnouncementMB(
          editingId,
          {
            title: normalizedTitle,
            content: normalizedContent,
          },
        );

        setMessage(
          "Announcement updated successfully.",
        );
      } else {
        await createCourseAnnouncementMB(
          normalizedCourseId,
          {
            title: normalizedTitle,
            content: normalizedContent,
          },
        );

        setMessage(
          "Announcement created successfully.",
        );
      }

      resetFormMB();

      await loadAnnouncementsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handlePublishMB(
    announcementId: number,
  ) {
    if (isSubmitting) {
      return;
    }

    if (!canPublishMB) {
      setError(
        "You cannot publish announcements in this course.",
      );
      return;
    }

    if (
      !window.confirm(
        "Publish this announcement?",
      )
    ) {
      return;
    }

    setIsSubmitting(true);
    setError("");
    setMessage("");

    try {
      await publishCourseAnnouncementMB(
        announcementId,
      );

      setMessage(
        "Announcement published successfully.",
      );

      await loadAnnouncementsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleDeleteMB(
    announcementId: number,
  ) {
    if (isSubmitting) {
      return;
    }

    if (!canDeleteMB) {
      setError(
        "You cannot delete announcements in this course.",
      );
      return;
    }

    if (
      !window.confirm(
        "Delete this announcement?",
      )
    ) {
      return;
    }

    setIsSubmitting(true);
    setError("");
    setMessage("");

    try {
      await deleteCourseAnnouncementMB(
        announcementId,
      );

      setMessage(
        "Announcement deleted successfully.",
      );

      if (editingId === announcementId) {
        resetFormMB();
      }

      await loadAnnouncementsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) {
    return <p>Loading course announcements...</p>;
  }

  return (
    <section className="page-section">
      <header className="page-header">
        <h1>Course Announcements</h1>

        <Link to="/instructor/courses">
          Back to courses
        </Link>
      </header>

      {error && (
        <p className="form-error" role="alert">
          {error}
        </p>
      )}

      {message && (
        <p className="form-success" role="status">
          {message}
        </p>
      )}

      {(canCreateMB || editingId !== null) && (
        <form
          className="data-form"
          onSubmit={handleSaveMB}
        >
          <h2>
            {editingId === null
              ? "Create announcement"
              : "Edit announcement"}
          </h2>

          <label htmlFor="announcement-title">
            Title
          </label>

          <input
            id="announcement-title"
            value={title}
            onChange={(event) =>
              setTitle(event.target.value)
            }
            minLength={3}
            maxLength={200}
            required
          />

          <label htmlFor="announcement-content">
            Content
          </label>

          <textarea
            id="announcement-content"
            value={content}
            onChange={(event) =>
              setContent(event.target.value)
            }
            minLength={5}
            maxLength={20000}
            rows={6}
            required
          />

          <div className="form-actions">
            <button
              type="submit"
              disabled={isSubmitting}
            >
              {isSubmitting
                ? "Saving..."
                : editingId === null
                  ? "Create announcement"
                  : "Save changes"}
            </button>

            {editingId !== null && (
              <button
                type="button"
                onClick={resetFormMB}
                disabled={isSubmitting}
              >
                Cancel editing
              </button>
            )}
          </div>
        </form>
      )}

      <h2>Existing announcements</h2>

      {announcements.length === 0 ? (
        <p>No announcements were found.</p>
      ) : (
        <div className="data-list">
          {announcements.map((announcement) => (
            <article
              className="data-card"
              key={announcement.id}
            >
              <h3>{announcement.title}</h3>

              <p>{announcement.content}</p>

              <p>
                Status:{" "}
                {announcement.is_published
                  ? "Published"
                  : "Draft"}
              </p>

              {announcement.published_at && (
                <p>
                  Published at:{" "}
                  {new Date(
                    announcement.published_at,
                  ).toLocaleString()}
                </p>
              )}

              <div className="form-actions">
                {canUpdateMB && (
                  <button
                    type="button"
                    disabled={isSubmitting}
                    onClick={() =>
                      handleEditMB(announcement)
                    }
                  >
                    Edit
                  </button>
                )}

                {canPublishMB &&
                  !announcement.is_published && (
                    <button
                      type="button"
                      disabled={isSubmitting}
                      onClick={() =>
                        void handlePublishMB(
                          announcement.id,
                        )
                      }
                    >
                      Publish
                    </button>
                  )}

                {canDeleteMB && (
                  <button
                    type="button"
                    disabled={isSubmitting}
                    onClick={() =>
                      void handleDeleteMB(
                        announcement.id,
                      )
                    }
                  >
                    Delete
                  </button>
                )}
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}