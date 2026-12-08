import {
  useEffect,
  useState,
  type FormEvent,
} from "react";

import { Link, useParams } from "react-router-dom";

import { handleApiErrorMB } from "../../../lib/axios";

import {
  createDiscussionReplyMB,
  createDiscussionThreadMB,
  getCourseDiscussionsMB,
  getDiscussionThreadDetailsMB,
} from "../api/studentApi";

import type {
  DiscussionReplyMB,
  DiscussionThreadMB,
  PaginatedResponseMB,
} from "../types/studentTypes";

type DiscussionDetailsMB = {
  thread: DiscussionThreadMB;
  replies: PaginatedResponseMB<DiscussionReplyMB>;
};

export default function CourseDiscussionsPageMB() {
  const { courseId } = useParams();

  const [threads, setThreads] = useState<DiscussionThreadMB[]>([]);
  const [selectedThread, setSelectedThread] =
    useState<DiscussionDetailsMB | null>(null);

  const [threadTitle, setThreadTitle] = useState("");
  const [threadContent, setThreadContent] = useState("");
  const [replyContent, setReplyContent] = useState("");

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function loadThreadsMB() {
    if (!courseId || !Number.isInteger(Number(courseId))) {
      setError("Invalid course identifier.");
      setLoading(false);
      return;
    }

    try {
      setError("");

      const response = await getCourseDiscussionsMB(
        Number(courseId),
      );

      setThreads(response.items);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    setLoading(true);
    void loadThreadsMB();
  }, [courseId]);

  async function handleCreateThreadMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!courseId) {
      return;
    }

    try {
      setSubmitting(true);
      setError("");
      setSuccess("");

      await createDiscussionThreadMB(Number(courseId), {
        title: threadTitle.trim(),
        content: threadContent.trim(),
      });

      setThreadTitle("");
      setThreadContent("");
      setSuccess("Discussion created successfully.");

      await loadThreadsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setSubmitting(false);
    }
  }

  async function handleOpenThreadMB(threadId: number) {
    try {
      setError("");
      setSelectedThread(null);

      const response =
        await getDiscussionThreadDetailsMB(threadId);

      setSelectedThread(response);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    }
  }

  async function handleCreateReplyMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!selectedThread || !replyContent.trim()) {
      return;
    }

    try {
      setSubmitting(true);
      setError("");
      setSuccess("");

      await createDiscussionReplyMB(
        selectedThread.thread.id,
        {
          content: replyContent.trim(),
        },
      );

      setReplyContent("");

      const refreshedThread =
        await getDiscussionThreadDetailsMB(
          selectedThread.thread.id,
        );

      setSelectedThread(refreshedThread);
      setSuccess("Reply submitted successfully.");
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return (
      <div className="page-loading">
        Loading discussions...
      </div>
    );
  }

  return (
    <section className="page-container">
      <div className="page-header">
        <h1>Course discussions</h1>

        <Link
          className="ui-button ui-button-secondary"
          to={`/student/courses/${courseId}/learn`}
        >
          Back to course
        </Link>
      </div>

      {error && (
        <div className="error-state">
          {error}
        </div>
      )}

      {success && (
        <p className="form-success">
          {success}
        </p>
      )}

      <form
        className="data-form"
        onSubmit={handleCreateThreadMB}
      >
        <h2>Start a discussion</h2>

        <label className="form-control">
          Discussion title

          <input
            value={threadTitle}
            onChange={(event) =>
              setThreadTitle(event.target.value)
            }
            minLength={3}
            maxLength={200}
            required
          />
        </label>

        <label className="form-control">
          Discussion content

          <textarea
            value={threadContent}
            onChange={(event) =>
              setThreadContent(event.target.value)
            }
            minLength={5}
            maxLength={20000}
            rows={5}
            required
          />
        </label>

        <button
          className="ui-button"
          type="submit"
          disabled={submitting}
        >
          {submitting
            ? "Submitting..."
            : "Create discussion"}
        </button>
      </form>

      <div className="data-list">
        <h2>Discussion threads</h2>

        {threads.length === 0 ? (
          <div className="empty-state">
            No discussion threads are available.
          </div>
        ) : (
          threads.map((thread) => (
            <article
              className="data-card"
              key={thread.id}
            >
              <h3>{thread.title}</h3>
              <p>{thread.content}</p>

              <p>
                <span className="status-badge">
                  {thread.status}
                </span>
              </p>

              <button
                type="button"
                className="ui-button"
                onClick={() =>
                  void handleOpenThreadMB(thread.id)
                }
              >
                Open discussion
              </button>
            </article>
          ))
        )}
      </div>

      {selectedThread && (
        <section className="ui-card">
          <h2>{selectedThread.thread.title}</h2>
          <p>{selectedThread.thread.content}</p>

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
                  <p>{reply.content}</p>

                  <small>
                    {new Date(
                      reply.created_at,
                    ).toLocaleString()}
                  </small>
                </article>
              ))}
            </div>
          )}

          {selectedThread.thread.status === "open" && (
            <form
              className="data-form"
              onSubmit={handleCreateReplyMB}
            >
              <label className="form-control">
                Your reply

                <textarea
                  value={replyContent}
                  onChange={(event) =>
                    setReplyContent(event.target.value)
                  }
                  maxLength={10000}
                  rows={4}
                  required
                />
              </label>

              <button
                className="ui-button"
                type="submit"
                disabled={submitting}
              >
                {submitting
                  ? "Submitting..."
                  : "Submit reply"}
              </button>
            </form>
          )}
        </section>
      )}
    </section>
  );
}