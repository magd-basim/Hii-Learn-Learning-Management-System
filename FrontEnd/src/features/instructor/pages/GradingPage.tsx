import { useEffect, useState, type FormEvent } from "react";
import { useParams } from "react-router-dom";
import axios from "axios";

import type {
  GradeMB,
  SubmissionMB,
  AssignmentMB,
} from "../types/instructorTypes";

import {
  getSubmissionDetailsMB,
  gradeSubmissionMB,
} from "../api/instructorApi";

import {
  getCurrentUserPermissionsMB,
} from "../../auth/api/authApi";

import apiClientMB, {
  handleApiErrorMB,
} from "../../../lib/axios";

export default function GradingPageMB() {
  const { submissionId } = useParams<{
    submissionId: string;
  }>();

  const [submission, setSubmission] =
    useState<SubmissionMB | null>(null);

  const [score, setScore] = useState("0");
  const [feedback, setFeedback] = useState("");

  const [grade, setGrade] =
    useState<GradeMB | null>(null);

  const [maxScore, setMaxScore] =
    useState<number | null>(null);

  const [canGrade, setCanGrade] = useState(false);

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    let isMountedMB = true;

    async function loadSubmissionMB() {
      if (
        !submissionId ||
        !Number.isInteger(Number(submissionId)) ||
        Number(submissionId) <= 0
      ) {
        setError("Invalid submission identifier.");
        setIsLoading(false);
        return;
      }

      const normalizedSubmissionId = Number(submissionId);

      try {
        const submissionResponse =
          await getSubmissionDetailsMB(
            normalizedSubmissionId,
          );

        const assignmentResponse =
          await apiClientMB.get<AssignmentMB>(
            `/assignments/${submissionResponse.assignment_id}`,
          );

        const assignment = assignmentResponse.data;

        const permissionItems =
          await getCurrentUserPermissionsMB(
            "course",
            assignment.course_id,
          );

        const hasGradingPermission =
          permissionItems.some(
            (item) => item.code === "submission.grade",
          );

        if (!isMountedMB) return;

        setSubmission(submissionResponse);
        setMaxScore(Number(assignment.max_score));
        setCanGrade(hasGradingPermission);

        if (!hasGradingPermission) {
          return;
        }

        try {
          const gradeResponse =
            await apiClientMB.get<GradeMB>(
              `/submissions/${normalizedSubmissionId}/grade`,
            );

          if (isMountedMB) {
            setGrade(gradeResponse.data);
            setScore(String(gradeResponse.data.score));
            setFeedback(gradeResponse.data.feedback ?? "");
          }
        } catch (gradeError) {
          if (
            axios.isAxiosError(gradeError) &&
            gradeError.response?.status === 404
          ) {
            if (isMountedMB) {
              setGrade(null);
              setScore("0");
              setFeedback("");
            }
          } else {
            throw gradeError;
          }
        }
      } catch (requestError) {
        if (isMountedMB) {
          setError(handleApiErrorMB(requestError));
        }
      } finally {
        if (isMountedMB) {
          setIsLoading(false);
        }
      }
    }

    void loadSubmissionMB();

    return () => {
      isMountedMB = false;
    };
  }, [submissionId]);

  async function handleGradeMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!submissionId || !submission) return;

    if (!canGrade) {
      setError("You do not have permission to grade submissions.");
      return;
    }

    const normalizedScore = Number(score);

    if (!Number.isFinite(normalizedScore) || normalizedScore < 0) {
      setError("Enter a valid non-negative score.");
      return;
    }

    if (
      maxScore === null ||
      !Number.isFinite(maxScore) ||
      normalizedScore > maxScore
    ) {
      setError(
        `The score cannot exceed ${maxScore ?? "the maximum score"}.`,
      );
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      const result = await gradeSubmissionMB(
        Number(submissionId),
        normalizedScore,
        feedback,
      );

      setGrade(result);
      setScore(String(result.score));
      setFeedback(result.feedback ?? "");

      setMessage("Submission grade saved successfully.");
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) {
    return <p>Loading submission...</p>;
  }

  if (!submission) {
    return (
      <p className="form-error">
        {error || "Submission not found."}
      </p>
    );
  }

  return (
    <section className="page-section">
      <h1>Review Submission</h1>

      {error && (
        <p className="form-error">{error}</p>
      )}

      {message && (
        <p className="form-success">{message}</p>
      )}

      <article className="data-card">
        <p>Submission ID: {submission.id}</p>
        <p>Student ID: {submission.student_id}</p>
        <p>Assignment ID: {submission.assignment_id}</p>
        <p>Attempt: {submission.attempt_number}</p>
        <p>Status: {submission.status}</p>
        <p>Late: {submission.is_late ? "Yes" : "No"}</p>

        <h2>Text answer</h2>

        <p>
          {submission.text_answer ||
            "No text answer submitted."}
        </p>

        <p>
          Maximum score: {maxScore ?? "Unavailable"}
        </p>
      </article>

      {!canGrade ? (
        <p className="form-error">
          You can view this submission but do not have permission
          to grade it.
        </p>
      ) : (
        <form
          className="data-form"
          onSubmit={handleGradeMB}
        >
          <h2>
            {grade ? "Update existing grade" : "Grade submission"}
          </h2>

          <label>Score</label>

          <input
            type="number"
            min="0"
            max={maxScore ?? undefined}
            step="0.01"
            value={score}
            onChange={(event) =>
              setScore(event.target.value)
            }
            required
          />

          <label>Feedback</label>

          <textarea
            value={feedback}
            onChange={(event) =>
              setFeedback(event.target.value)
            }
            maxLength={10000}
          />

          <button
            type="submit"
            disabled={isSubmitting}
          >
            {isSubmitting
              ? "Saving grade..."
              : grade
                ? "Update grade"
                : "Save grade"}
          </button>
        </form>
      )}

      {grade && (
        <article className="data-card">
          <h2>Current saved grade</h2>

          <p>Score: {grade.score}</p>

          <p>
            Feedback: {grade.feedback ?? "No feedback"}
          </p>

          <p>
            Graded at:{" "}
            {new Date(
              grade.graded_at,
            ).toLocaleString()}
          </p>
        </article>
      )}
    </section>
  );
}
