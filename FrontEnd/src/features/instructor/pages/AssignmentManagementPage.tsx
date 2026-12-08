import { useEffect, useState, type FormEvent } from "react";
import { Link, useParams } from "react-router-dom";

import type { AssignmentMB } from "../types/instructorTypes";

import {
  closeAssignmentMB,
  createAssignmentMB,
  getCourseAssignmentsMB,
  publishAssignmentMB,
} from "../api/instructorApi";

import {
  getCurrentUserPermissionsMB,
} from "../../auth/api/authApi";

import { handleApiErrorMB } from "../../../lib/axios";

export default function AssignmentManagementPageMB() {
  const { courseId } = useParams<{ courseId: string }>();

  const [assignments, setAssignments] = useState<AssignmentMB[]>([]);
  const [coursePermissions, setCoursePermissions] = useState<string[]>([]);

  const [formData, setFormData] = useState({
    title: "",
    description: "",
    instructions: "",
    max_score: "100",
    due_date: "",
    allow_late_submission: false,
    allow_resubmission: false,
    max_attempts: "1",
  });

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const canCreateAssignmentMB =
    coursePermissions.includes("assignment.create");

  const canUpdateAssignmentMB =
    coursePermissions.includes("assignment.update");

  const canReadSubmissionsMB =
    coursePermissions.includes("submission.read");

  async function loadAssignmentsMB() {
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
        assignmentResponse,
        permissionResponse,
      ] = await Promise.all([
        getCourseAssignmentsMB(normalizedCourseId),
        getCurrentUserPermissionsMB(
          "course",
          normalizedCourseId,
        ),
      ]);

      setAssignments(assignmentResponse.items);

      setCoursePermissions(
        permissionResponse.map((item) => item.code),
      );
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadAssignmentsMB();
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

  async function handleCreateAssignmentMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!canCreateAssignmentMB) {
      setError("You do not have permission to create assignments.");
      return;
    }

    if (!courseId) return;

    const maxScore = Number(formData.max_score);
    const maxAttempts = Number(formData.max_attempts);

    if (!Number.isFinite(maxScore) || maxScore <= 0) {
      setError("Maximum score must be greater than zero.");
      return;
    }

    if (
      !Number.isInteger(maxAttempts) ||
      maxAttempts < 1
    ) {
      setError("Maximum attempts must be a positive integer.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      const dueDate = formData.due_date
        ? new Date(formData.due_date)
        : null;

      if (dueDate && Number.isNaN(dueDate.getTime())) {
        setError("Invalid assignment due date.");
        return;
      }

      await createAssignmentMB(Number(courseId), {
        title: formData.title.trim(),
        description: formData.description.trim() || null,
        instructions: formData.instructions.trim(),
        max_score: maxScore,
        due_date: dueDate ? dueDate.toISOString() : null,
        allow_late_submission: formData.allow_late_submission,
        allow_resubmission: formData.allow_resubmission,
        max_attempts: maxAttempts,
      });

      setFormData((current) => ({
        ...current,
        title: "",
        description: "",
        instructions: "",
      }));

      setMessage("Assignment created successfully.");

      await loadAssignmentsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleAssignmentActionMB(
    action: () => Promise<unknown>,
    successMessage: string,
  ) {
    if (!canUpdateAssignmentMB) {
      setError("You do not have permission to update assignments.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await action();

      setMessage(successMessage);

      await loadAssignmentsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) {
    return <p>Loading assignments...</p>;
  }

  return (
    <section className="page-section">
      <h1>Assignment Management</h1>

      {error && <p className="form-error">{error}</p>}
      {message && <p className="form-success">{message}</p>}

      {canCreateAssignmentMB && (
        <form
          className="data-form"
          onSubmit={handleCreateAssignmentMB}
        >
          <h2>Create assignment</h2>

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
            maxLength={5000}
          />

          <label>Instructions</label>

          <textarea
            value={formData.instructions}
            onChange={(event) =>
              updateFieldMB("instructions", event.target.value)
            }
            minLength={5}
            maxLength={20000}
            required
          />

          <label>Maximum score</label>

          <input
            type="number"
            min="0.01"
            step="0.01"
            value={formData.max_score}
            onChange={(event) =>
              updateFieldMB("max_score", event.target.value)
            }
            required
          />

          <label>Due date</label>

          <input
            type="datetime-local"
            value={formData.due_date}
            onChange={(event) =>
              updateFieldMB("due_date", event.target.value)
            }
          />

          <label>
            <input
              type="checkbox"
              checked={formData.allow_late_submission}
              onChange={(event) =>
                updateFieldMB(
                  "allow_late_submission",
                  event.target.checked,
                )
              }
            />
            Allow late submission
          </label>

          <label>
            <input
              type="checkbox"
              checked={formData.allow_resubmission}
              onChange={(event) =>
                updateFieldMB(
                  "allow_resubmission",
                  event.target.checked,
                )
              }
            />
            Allow resubmission
          </label>

          <label>Maximum attempts</label>

          <input
            type="number"
            min="1"
            step="1"
            value={formData.max_attempts}
            onChange={(event) =>
              updateFieldMB("max_attempts", event.target.value)
            }
            required
          />

          <button type="submit" disabled={isSubmitting}>
            Create assignment
          </button>
        </form>
      )}

      <h2>Existing assignments</h2>

      {assignments.length === 0 ? (
        <p>No assignments found.</p>
      ) : (
        assignments.map((assignment) => (
          <article className="data-card" key={assignment.id}>
            <h3>{assignment.title}</h3>

            <p>Status: {assignment.status}</p>
            <p>Maximum score: {assignment.max_score}</p>
            <p>Attempts: {assignment.max_attempts}</p>

            <p>
              Due date:{" "}
              {assignment.due_date
                ? new Date(
                    assignment.due_date,
                  ).toLocaleString()
                : "No due date"}
            </p>

            <div className="form-actions">
              {canReadSubmissionsMB && (
                <Link
                  to={`/instructor/assignments/${assignment.id}/submissions`}
                >
                  View submissions
                </Link>
              )}

              {canUpdateAssignmentMB &&
                assignment.status === "draft" && (
                  <button
                    type="button"
                    disabled={isSubmitting}
                    onClick={() =>
                      void handleAssignmentActionMB(
                        () => publishAssignmentMB(assignment.id),
                        "Assignment published.",
                      )
                    }
                  >
                    Publish
                  </button>
                )}

              {canUpdateAssignmentMB &&
                assignment.status === "published" && (
                  <button
                    type="button"
                    disabled={isSubmitting}
                    onClick={() =>
                      void handleAssignmentActionMB(
                        () => closeAssignmentMB(assignment.id),
                        "Assignment closed.",
                      )
                    }
                  >
                    Close
                  </button>
                )}
            </div>
          </article>
        ))
      )}
    </section>
  );
}
