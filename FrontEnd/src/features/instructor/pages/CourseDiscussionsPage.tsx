import {
  useEffect,
  useState,
  type FormEvent,
} from "react";
import "../instructor.css";

import { Link, useParams } from "react-router-dom";

import type {
  DiscussionReplyMB,
  DiscussionThreadMB,
  PaginatedResponseMB,
} from "../../student/types/studentTypes";

import {
  closeCourseDiscussionMB,
  createCourseDiscussionMB,
  createCourseDiscussionReplyMB,
  deleteCourseDiscussionMB,
  deleteCourseDiscussionReplyMB,
  getCourseDiscussionDetailsMB,
  getCourseDiscussionsMB,
  updateCourseDiscussionMB,
  updateCourseDiscussionReplyMB,
} from "../api/instructorApi";

import {
  getCurrentUserPermissionsMB,
} from "../../auth/api/authApi";
import { useAuthMB } from "../../auth/context/AuthContext";

import { handleApiErrorMB } from "../../../lib/axios";

type DiscussionDetailsMB = {
  thread: DiscussionThreadMB;
  replies: PaginatedResponseMB<DiscussionReplyMB>;
};

export default function CourseDiscussionsPageMB() {
  const { courseId } = useParams<{ courseId: string }>();

  const { user } = useAuthMB();

  const normalizedCourseId = Number(courseId);

  const [threads, setThreads] = useState<DiscussionThreadMB[]>([]);
  const [permissions, setPermissions] = useState<string[]>([]);

  const [selectedThread, setSelectedThread] =
    useState<DiscussionDetailsMB | null>(null);

  const [editingThreadId, setEditingThreadId] =
    useState<number | null>(null);

  const [editingReplyId, setEditingReplyId] =
    useState<number | null>(null);

  const [editingReplyContent, setEditingReplyContent] =
    useState("");

  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [replyContent, setReplyContent] = useState("");

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isLoadingThread, setIsLoadingThread] = useState(false);

  const canCreateMB = permissions.includes("discussion.create");
  const canUpdateMB = permissions.includes("discussion.update");
  const canCloseMB = permissions.includes("discussion.close");
  const canDeleteMB = permissions.includes("discussion.delete");

  const canCreateReplyMB = permissions.includes(
    "discussion_reply.create",
  );

  const canModerateRepliesMB = permissions.includes(
    "discussion_reply.update",
  );

  function canManageReplyMB(reply: DiscussionReplyMB): boolean {
    if (canModerateRepliesMB) {
      return true;
    }

    if (!user || reply.created_by !== user.id) {
      return false;
    }

    const createdAtMB = new Date(reply.created_at).getTime();

    if (Number.isNaN(createdAtMB)) {
      return false;
    }

    const editDeadlineMB =
      createdAtMB + 15 * 60 * 1000;

    return Date.now() <= editDeadlineMB;
  }

  function startReplyEditMB(reply: DiscussionReplyMB) {
    if (!canManageReplyMB(reply)) {
      setError("You can no longer edit this reply.");
      return;
    }

    setEditingReplyId(reply.id);
    setEditingReplyContent(reply.content);

    setError("");
    setMessage("");
  }

  async function handleSaveReplyMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!selectedThread || editingReplyId === null) {
      return;
    }

    const normalizedContentMB = editingReplyContent.trim();

    if (!normalizedContentMB) {
      setError("Reply content is required.");
      return;
    }

    setIsSubmitting(true);
    setError("");
    setMessage("");

    try {
      await updateCourseDiscussionReplyMB(
        editingReplyId,
        {
          content: normalizedContentMB,
        },
      );

      const refreshedMB =
        await getCourseDiscussionDetailsMB(
          selectedThread.thread.id,
        );

      setSelectedThread(refreshedMB);
      setEditingReplyId(null);
      setEditingReplyContent("");

      setMessage("Reply updated successfully.");
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleDeleteReplyMB(
    reply: DiscussionReplyMB,
  ) {
    if (!canManageReplyMB(reply)) {
      setError("You can no longer delete this reply.");
      return;
    }

    if (!window.confirm("Delete this discussion reply?")) {
      return;
    }

    if (!selectedThread) {
      return;
    }

    setIsSubmitting(true);
    setError("");
    setMessage("");

    try {
      await deleteCourseDiscussionReplyMB(reply.id);

      const refreshedMB =
        await getCourseDiscussionDetailsMB(
          selectedThread.thread.id,
        );

      setSelectedThread(refreshedMB);

      if (editingReplyId === reply.id) {
        setEditingReplyId(null);
        setEditingReplyContent("");
      }

      setMessage("Reply deleted successfully.");
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function loadDiscussionsMB() {
    if (
      !courseId ||
      !Number.isInteger(normalizedCourseId) ||
      normalizedCourseId <= 0
    ) {
      setError("Invalid course ID.");
      setIsLoading(false);
      setThreads([]);
      setPermissions([]);
      return;
    }

    setIsLoading(true);
    setError("");

    try {
      const [
        discussionResponse,
        permissionResponse,
      ] = await Promise.all([
        getCourseDiscussionsMB(normalizedCourseId),
        getCurrentUserPermissionsMB(
          "course",
          normalizedCourseId,
        ),
      ]);

      setThreads(discussionResponse.items);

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
    void loadDiscussionsMB();
  }, [courseId]);

  function resetFormMB() {
    setEditingThreadId(null);
    setTitle("");
    setContent("");
  }

  async function handleSaveThreadMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (editingThreadId === null && !canCreateMB) {
      setError("You cannot create discussions in this course.");
      return;
    }

    if (editingThreadId !== null && !canUpdateMB) {
      setError("You cannot update discussions in this course.");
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
      if (editingThreadId !== null) {
        await updateCourseDiscussionMB(
          editingThreadId,
          {
            title: normalizedTitle,
            content: normalizedContent,
          },
        );

        setMessage("Discussion updated successfully.");
      } else {
        await createCourseDiscussionMB(
          normalizedCourseId,
          {
            title: normalizedTitle,
            content: normalizedContent,
          },
        );

        setMessage("Discussion created successfully.");
      }

      resetFormMB();

      await loadDiscussionsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleOpenThreadMB(threadId: number) {
    setError("");
    setMessage("");
    setIsLoadingThread(true);

    try {
      const response =
        await getCourseDiscussionDetailsMB(threadId);

      setSelectedThread(response);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoadingThread(false);
    }
  }

  async function handleCreateReplyMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!selectedThread) {
      return;
    }

    const normalizedReply = replyContent.trim();

    if (!normalizedReply) {
      setError("Reply content is required.");
      return;
    }

    if (!canCreateReplyMB) {
      setError("You cannot reply in this course.");
      return;
    }

    if (selectedThread.thread.status !== "open") {
      setError("This discussion is closed.");
      return;
    }

    setIsSubmitting(true);
    setError("");
    setMessage("");

    try {
      await createCourseDiscussionReplyMB(
        selectedThread.thread.id,
        {
          content: normalizedReply,
        },
      );

      setReplyContent("");

      const refreshed =
        await getCourseDiscussionDetailsMB(
          selectedThread.thread.id,
        );

      setSelectedThread(refreshed);
      setMessage("Reply added successfully.");
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleCloseThreadMB(threadId: number) {
    if (!canCloseMB) {
      setError("You cannot close discussions in this course.");
      return;
    }

    if (!window.confirm("Close this discussion?")) {
      return;
    }

    setIsSubmitting(true);
    setError("");
    setMessage("");

    try {
      await closeCourseDiscussionMB(threadId);

      if (selectedThread?.thread.id === threadId) {
        const refreshed =
          await getCourseDiscussionDetailsMB(threadId);

        setSelectedThread(refreshed);
      }

      setMessage("Discussion closed successfully.");

      await loadDiscussionsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleDeleteThreadMB(threadId: number) {
    if (!canDeleteMB) {
      setError("You cannot delete discussions in this course.");
      return;
    }

    if (
      !window.confirm(
        "Delete this discussion and its replies?",
      )
    ) {
      return;
    }

    setIsSubmitting(true);
    setError("");
    setMessage("");

    try {
      await deleteCourseDiscussionMB(threadId);

      if (selectedThread?.thread.id === threadId) {
        setSelectedThread(null);
      }

      if (editingThreadId === threadId) {
        resetFormMB();
      }

      setMessage("Discussion deleted successfully.");

      await loadDiscussionsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  function handleEditThreadMB(
    thread: DiscussionThreadMB,
  ) {
    setEditingThreadId(thread.id);
    setTitle(thread.title);
    setContent(thread.content);
    setError("");
    setMessage("");
  }

  if (isLoading) {
    return <p>Loading course discussions...</p>;
  }

  return (
    <section className="page-section">
      <header className="page-header">
        <h1>Course Discussions</h1>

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

      {(canCreateMB || editingThreadId !== null) && (
        <form
          className="data-form"
          onSubmit={handleSaveThreadMB}
        >
          <h2>
            {editingThreadId === null
              ? "Create discussion"
              : "Edit discussion"}
          </h2>

          <label htmlFor="discussion-title">
            Title
          </label>

          <input
            id="discussion-title"
            value={title}
            onChange={(event) =>
              setTitle(event.target.value)
            }
            minLength={3}
            maxLength={200}
            required
          />

          <label htmlFor="discussion-content">
            Content
          </label>

          <textarea
            id="discussion-content"
            value={content}
            onChange={(event) =>
              setContent(event.target.value)
            }
            minLength={5}
            maxLength={20000}
            rows={5}
            required
          />

          <div className="form-actions">
            <button
              type="submit"
              disabled={isSubmitting}
            >
              {isSubmitting
                ? "Saving..."
                : editingThreadId === null
                  ? "Create discussion"
                  : "Save changes"}
            </button>

            {editingThreadId !== null && (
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

      <h2>Discussion threads</h2>

      {threads.length === 0 ? (
        <p>No discussions were found.</p>
      ) : (
        <div className="data-list">
          {threads.map((thread) => (
            <article
              className="data-card"
              key={thread.id}
            >
              <h3>{thread.title}</h3>

              <p>{thread.content}</p>

              <p>Status: {thread.status}</p>

              <div className="form-actions">
                <button
                  type="button"
                  disabled={isLoadingThread}
                  onClick={() =>
                    void handleOpenThreadMB(thread.id)
                  }
                >
                  View replies
                </button>

                {canUpdateMB && (
                  <button
                    type="button"
                    disabled={isSubmitting}
                    onClick={() =>
                      handleEditThreadMB(thread)
                    }
                  >
                    Edit
                  </button>
                )}

                {canCloseMB &&
                  thread.status === "open" && (
                    <button
                      type="button"
                      disabled={isSubmitting}
                      onClick={() =>
                        void handleCloseThreadMB(thread.id)
                      }
                    >
                      Close
                    </button>
                  )}

                {canDeleteMB && (
                  <button
                    type="button"
                    disabled={isSubmitting}
                    onClick={() =>
                      void handleDeleteThreadMB(thread.id)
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

      {isLoadingThread && (
        <p>Loading discussion details...</p>
      )}

      {selectedThread && (
        <section className="data-card">
          <h2>{selectedThread.thread.title}</h2>

          <p>{selectedThread.thread.content}</p>

          <p>
            Status: {selectedThread.thread.status}
          </p>

          <h3>Replies</h3>

          {selectedThread.replies.items.length === 0 ? (
            <p>No replies yet.</p>
          ) : (
            <div className="data-list">
              {selectedThread.replies.items.map((reply) => (
                <article
                  className="data-card"
                  key={reply.id}
                >
                  {editingReplyId === reply.id ? (
                    <form
                      className="data-form"
                      onSubmit={handleSaveReplyMB}
                    >
                      <label htmlFor={`reply-edit-${reply.id}`}>
                        Edit reply
                      </label>

                      <textarea
                        id={`reply-edit-${reply.id}`}
                        value={editingReplyContent}
                        onChange={(event) =>
                          setEditingReplyContent(event.target.value)
                        }
                        minLength={1}
                        maxLength={10000}
                        rows={4}
                        required
                      />

                      <div className="form-actions">
                        <button
                          type="submit"
                          disabled={isSubmitting}
                        >
                          Save reply
                        </button>

                        <button
                          type="button"
                          disabled={isSubmitting}
                          onClick={() => {
                            setEditingReplyId(null);
                            setEditingReplyContent("");
                          }}
                        >
                          Cancel
                        </button>
                      </div>
                    </form>
                  ) : (
                    <>
                      <p>{reply.content}</p>

                      <small>
                        {new Date(
                          reply.created_at,
                        ).toLocaleString()}
                      </small>

                      {canManageReplyMB(reply) && (
                        <div className="form-actions">
                          <button
                            type="button"
                            disabled={isSubmitting}
                            onClick={() => startReplyEditMB(reply)}
                          >
                            Edit reply
                          </button>

                          <button
                            type="button"
                            disabled={isSubmitting}
                            onClick={() =>
                              void handleDeleteReplyMB(reply)
                            }
                          >
                            Delete reply
                          </button>
                        </div>
                      )}
                    </>
                  )}
                </article>
              ))}
            </div>
          )}

          {selectedThread.thread.status === "open" &&
            canCreateReplyMB && (
              <form
                className="data-form"
                onSubmit={handleCreateReplyMB}
              >
                <label htmlFor="discussion-reply">
                  Reply
                </label>

                <textarea
                  id="discussion-reply"
                  value={replyContent}
                  onChange={(event) =>
                    setReplyContent(event.target.value)
                  }
                  minLength={1}
                  maxLength={10000}
                  rows={4}
                  required
                />

                <button
                  type="submit"
                  disabled={isSubmitting}
                >
                  {isSubmitting
                    ? "Submitting..."
                    : "Submit reply"}
                </button>
              </form>
            )}

          {selectedThread.thread.status === "open" &&
            !canCreateReplyMB && (
              <p>
                You do not have permission to reply to
                this discussion.
              </p>
            )}
        </section>
      )}
    </section>
  );
}