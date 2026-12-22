import {
  useEffect,
  useState,
  type FormEvent,
} from "react";

import { Link, useParams } from "react-router-dom";

import type { AssignmentMB } from "../types/instructorTypes";

import {
  closeAssignmentMB,
  createAssignmentMB,
  getCourseAssignmentsMB,
  publishAssignmentMB,
  updateAssignmentMB,
} from "../api/instructorApi";

import {
  getCurrentUserPermissionsMB,
} from "../../auth/api/authApi";

import { handleApiErrorMB } from "../../../lib/axios";

type AssignmentFormMB = {
  title: string;
  description: string;
  instructions: string;
  max_score: string;
  due_date: string;
  allow_late_submission: boolean;
  allow_resubmission: boolean;
  max_attempts: string;
};

const EMPTY_FORM_MB: AssignmentFormMB = {
  title: "",
  description: "",
  instructions: "",
  max_score: "100",
  due_date: "",
  allow_late_submission: false,
  allow_resubmission: false,
  max_attempts: "1",
};

function toLocalDateTimeInputMB(value: string | null): string {
  if (!value) {
    return "";
  }

  const dateMB = new Date(value);

  if (Number.isNaN(dateMB.getTime())) {
    return "";
  }

  const timezoneOffsetMB =
    dateMB.getTimezoneOffset() * 60_000;

  return new Date(
    dateMB.getTime() - timezoneOffsetMB,
  )
    .toISOString()
    .slice(0, 16);
}

export default function AssignmentManagementPageMB() {
  const { courseId } = useParams<{ courseId: string }>();

  const normalizedCourseIdMB = Number(courseId);

  const [assignments, setAssignments] =
    useState<AssignmentMB[]>([]);

  const [coursePermissions, setCoursePermissions] =
    useState<string[]>([]);

  const [editingAssignmentId, setEditingAssignmentId] =
    useState<number | null>(null);

  const [formData, setFormData] =
    useState<AssignmentFormMB>(EMPTY_FORM_MB);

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
        assignmentResponseMB,
        permissionResponseMB,
      ] = await Promise.all([
        getCourseAssignmentsMB(
          normalizedCourseIdMB,
          1,
          100,
        ),

        getCurrentUserPermissionsMB(
          "course",
          normalizedCourseIdMB,
        ),
      ]);

      setAssignments(assignmentResponseMB.items);

      setCoursePermissions(
        permissionResponseMB.map(
          (permissionMB) => permissionMB.code,
        ),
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
    field: keyof AssignmentFormMB,
    value: string | boolean,
  ) {
    setFormData((currentMB) => ({
      ...currentMB,
      [field]: value,
    }));
  }

  function resetFormMB() {
    setEditingAssignmentId(null);
    setFormData(EMPTY_FORM_MB);
  }

  function handleEditAssignmentMB(
    assignmentMB: AssignmentMB,
  ) {
    if (!canUpdateAssignmentMB) {
      setError("You do not have permission to update assignments.");
      return;
    }

    if (assignmentMB.status !== "draft") {
      setError("Only draft assignments can be edited here.");
      return;
    }

    setEditingAssignmentId(assignmentMB.id);

    setFormData({
      title: assignmentMB.title,
      description: assignmentMB.description ?? "",
      instructions: assignmentMB.instructions,
      max_score: String(assignmentMB.max_score),
      due_date: toLocalDateTimeInputMB(
        assignmentMB.due_date,
      ),
      allow_late_submission:
        assignmentMB.allow_late_submission,
      allow_resubmission:
        assignmentMB.allow_resubmission,
      max_attempts: String(assignmentMB.max_attempts),
    });

    setError("");
    setMessage("");
  }

  async function handleSaveAssignmentMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    const isEditingMB = editingAssignmentId !== null;

    if (isEditingMB && !canUpdateAssignmentMB) {
      setError("You do not have permission to update assignments.");
      return;
    }

    if (!isEditingMB && !canCreateAssignmentMB) {
      setError("You do not have permission to create assignments.");
      return;
    }

    const normalizedTitleMB = formData.title.trim();
    const normalizedInstructionsMB =
      formData.instructions.trim();

    const normalizedMaxScoreMB = Number(formData.max_score);
    const normalizedMaxAttemptsMB = Number(
      formData.max_attempts,
    );

    if (normalizedTitleMB.length < 3) {
      setError("Assignment title must contain at least 3 characters.");
      return;
    }

    if (normalizedInstructionsMB.length < 5) {
      setError("Assignment instructions are too short.");
      return;
    }

    if (
      !Number.isFinite(normalizedMaxScoreMB) ||
      normalizedMaxScoreMB <= 0
    ) {
      setError("Maximum score must be greater than zero.");
      return;
    }

    if (
      !Number.isInteger(normalizedMaxAttemptsMB) ||
      normalizedMaxAttemptsMB < 1
    ) {
      setError("Maximum attempts must be a positive integer.");
      return;
    }

    const dueDateMB = formData.due_date
      ? new Date(formData.due_date)
      : null;

    if (
      dueDateMB &&
      Number.isNaN(dueDateMB.getTime())
    ) {
      setError("Invalid assignment due date.");
      return;
    }

    const requestDataMB = {
      title: normalizedTitleMB,
      description: formData.description.trim() || null,
      instructions: normalizedInstructionsMB,
      max_score: normalizedMaxScoreMB,
      due_date: dueDateMB
        ? dueDateMB.toISOString()
        : null,
      allow_late_submission:
        formData.allow_late_submission,
      allow_resubmission:
        formData.allow_resubmission,
      max_attempts: normalizedMaxAttemptsMB,
    };

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      if (editingAssignmentId !== null) {
        await updateAssignmentMB(
          editingAssignmentId,
          requestDataMB,
        );

        setMessage("Assignment updated successfully.");
      } else {
        await createAssignmentMB(
          normalizedCourseIdMB,
          requestDataMB,
        );

        setMessage("Assignment created successfully.");
      }

      resetFormMB();

      await loadAssignmentsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleAssignmentActionMB(
    actionMB: () => Promise<unknown>,
    successMessageMB: string,
  ) {
    if (!canUpdateAssignmentMB) {
      setError("You do not have permission to update assignments.");
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      await actionMB();

      setMessage(successMessageMB);

      await loadAssignmentsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) {
    return (
      <section className="instructor-page">
        <p>Loading assignments...</p>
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

          <h1>Assignment management</h1>

          <p>
            Create assessments, manage due dates, and review submissions.
          </p>
        </div>

        {courseId && (
          <Link
            className="instructor-secondary-action"
            to={`/instructor/courses/${courseId}/students`}
          >
            View students
          </Link>
        )}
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

      {(canCreateAssignmentMB || canUpdateAssignmentMB) && (
        <form
          className="instructor-form"
          onSubmit={handleSaveAssignmentMB}
        >
          <section className="instructor-form-section">
            <div className="instructor-form-section-heading">
              <span>01</span>

              <div>
                <h2>
                  {editingAssignmentId
                    ? "Edit draft assignment"
                    : "Create assignment"}
                </h2>

                <p>
                  Define the assessment instructions and submission rules.
                </p>
              </div>
            </div>

            <div className="instructor-form-grid">
              <div className="instructor-form-field instructor-form-field-full">
                <label htmlFor="assignment-title">
                  Title
                </label>

                <input
                  id="assignment-title"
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
                <label htmlFor="assignment-description">
                  Description
                </label>

                <textarea
                  id="assignment-description"
                  value={formData.description}
                  onChange={(event) =>
                    updateFieldMB("description", event.target.value)
                  }
                  maxLength={5000}
                  rows={3}
                />
              </div>

              <div className="instructor-form-field instructor-form-field-full">
                <label htmlFor="assignment-instructions">
                  Instructions
                </label>

                <textarea
                  id="assignment-instructions"
                  value={formData.instructions}
                  onChange={(event) =>
                    updateFieldMB("instructions", event.target.value)
                  }
                  minLength={5}
                  maxLength={20000}
                  rows={6}
                  required
                />
              </div>

              <div className="instructor-form-field">
                <label htmlFor="assignment-max-score">
                  Maximum score
                </label>

                <input
                  id="assignment-max-score"
                  type="number"
                  min="0.01"
                  step="0.01"
                  value={formData.max_score}
                  onChange={(event) =>
                    updateFieldMB("max_score", event.target.value)
                  }
                  required
                />
              </div>

              <div className="instructor-form-field">
                <label htmlFor="assignment-due-date">
                  Due date
                </label>

                <input
                  id="assignment-due-date"
                  type="datetime-local"
                  value={formData.due_date}
                  onChange={(event) =>
                    updateFieldMB("due_date", event.target.value)
                  }
                />
              </div>

              <div className="instructor-form-field">
                <label htmlFor="assignment-max-attempts">
                  Maximum attempts
                </label>

                <input
                  id="assignment-max-attempts"
                  type="number"
                  min="1"
                  step="1"
                  value={formData.max_attempts}
                  onChange={(event) =>
                    updateFieldMB("max_attempts", event.target.value)
                  }
                  required
                />
              </div>

              <div className="instructor-form-field">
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
              </div>
            </div>

            <div className="form-actions">
              <button
                type="submit"
                disabled={isSubmitting}
              >
                {isSubmitting
                  ? "Saving..."
                  : editingAssignmentId
                    ? "Save changes"
                    : "Create assignment"}
              </button>

              {editingAssignmentId !== null && (
                <button
                  type="button"
                  disabled={isSubmitting}
                  onClick={resetFormMB}
                >
                  Cancel editing
                </button>
              )}
            </div>
          </section>
        </form>
      )}

      <section className="instructor-content-section">
        <h2>Existing assignments</h2>

        {assignments.length === 0 ? (
          <div className="instructor-empty-state">
            <h3>No assignments found</h3>
            <p>Create an assignment to start collecting student work.</p>
          </div>
        ) : (
          <div className="data-list">
            {assignments.map((assignmentMB) => (
              <article
                className="data-card"
                key={assignmentMB.id}
              >
                <div className="instructor-section-heading">
                  <div>
                    <h3>{assignmentMB.title}</h3>
                    <p>
                      Assignment #{assignmentMB.id}
                    </p>
                  </div>

                  <span
                    className={`instructor-status instructor-status-${assignmentMB.status}`}
                  >
                    {assignmentMB.status}
                  </span>
                </div>

                <p>{assignmentMB.description ?? "No description"}</p>

                <dl className="details-list">
                  <dt>Maximum score</dt>
                  <dd>{assignmentMB.max_score}</dd>

                  <dt>Maximum attempts</dt>
                  <dd>{assignmentMB.max_attempts}</dd>

                  <dt>Late submissions</dt>
                  <dd>
                    {assignmentMB.allow_late_submission
                      ? "Allowed"
                      : "Not allowed"}
                  </dd>

                  <dt>Resubmissions</dt>
                  <dd>
                    {assignmentMB.allow_resubmission
                      ? "Allowed"
                      : "Not allowed"}
                  </dd>

                  <dt>Due date</dt>
                  <dd>
                    {assignmentMB.due_date
                      ? new Date(
                          assignmentMB.due_date,
                        ).toLocaleString()
                      : "No due date"}
                  </dd>
                </dl>

                <div className="form-actions">
                  {canReadSubmissionsMB && (
                    <Link
                      className="instructor-text-link"
                      to={`/instructor/assignments/${assignmentMB.id}/submissions`}
                    >
                      View submissions
                    </Link>
                  )}

                  {canUpdateAssignmentMB &&
                    assignmentMB.status === "draft" && (
                      <>
                        <button
                          type="button"
                          disabled={isSubmitting}
                          onClick={() =>
                            handleEditAssignmentMB(assignmentMB)
                          }
                        >
                          Edit draft
                        </button>

                        <button
                          type="button"
                          disabled={isSubmitting}
                          onClick={() =>
                            void handleAssignmentActionMB(
                              () =>
                                publishAssignmentMB(
                                  assignmentMB.id,
                                ),
                              "Assignment published.",
                            )
                          }
                        >
                          Publish
                        </button>
                      </>
                    )}

                  {canUpdateAssignmentMB &&
                    assignmentMB.status === "published" && (
                      <button
                        type="button"
                        disabled={isSubmitting}
                        onClick={() =>
                          void handleAssignmentActionMB(
                            () =>
                              closeAssignmentMB(
                                assignmentMB.id,
                              ),
                            "Assignment closed.",
                          )
                        }
                      >
                        Close assignment
                      </button>
                    )}
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
    </section>
  );
}