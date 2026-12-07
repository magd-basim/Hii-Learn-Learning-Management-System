import { useEffect, useState, type FormEvent } from "react";
import { useParams } from "react-router-dom";
import type {
  GradeMB,
  SubmissionMB,
} from "../types/instructorTypes";
import {
  getSubmissionDetailsMB,
  gradeSubmissionMB,
} from "../api/instructorApi";
import { handleApiErrorMB } from "../../../lib/axios";

export default function GradingPageMB() {
  const { submissionId } = useParams<{
    submissionId: string;
  }>();

  const [submission, setSubmission] =
    useState<SubmissionMB | null>(null);
  const [score, setScore] = useState("0");
  const [feedback, setFeedback] = useState("");
  const [grade, setGrade] = useState<GradeMB | null>(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    let isMountedMB = true;

    async function loadSubmissionMB() {
      if (!submissionId) return;

      try {
        const result = await getSubmissionDetailsMB(
          Number(submissionId),
        );

        if (isMountedMB) {
          setSubmission(result);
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

  async function handleGradeMB(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!submissionId) return;

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      const result = await gradeSubmissionMB(
        Number(submissionId),
        Number(score),
        feedback,
      );

      setGrade(result);
      setMessage("Submission graded successfully.");
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) return <p>Loading submission...</p>;

  if (!submission) {
    return <p className="form-error">{error || "Submission not found."}</p>;
  }

  return (
    <section className="page-section">
      <h1>Review Submission</h1>

      {error && <p className="form-error">{error}</p>}
      {message && <p className="form-success">{message}</p>}

      <article className="data-card">
        <p>Submission ID: {submission.id}</p>
        <p>Student ID: {submission.student_id}</p>
        <p>Attempt: {submission.attempt_number}</p>
        <p>Status: {submission.status}</p>
        <p>Late: {submission.is_late ? "Yes" : "No"}</p>

        <h2>Text answer</h2>
        <p>{submission.text_answer || "No text answer submitted."}</p>
      </article>

      <form className="data-form" onSubmit={handleGradeMB}>
        <h2>Grade submission</h2>

        <label>Score</label>
        <input
          type="number"
          min="0"
          step="0.01"
          value={score}
          onChange={(event) => setScore(event.target.value)}
          required
        />

        <label>Feedback</label>
        <textarea
          value={feedback}
          onChange={(event) => setFeedback(event.target.value)}
          maxLength={10000}
        />

        <button type="submit" disabled={isSubmitting}>
          {isSubmitting ? "Saving grade..." : "Save grade"}
        </button>
      </form>

      {grade && (
        <article className="data-card">
          <h2>Saved grade</h2>
          <p>Score: {grade.score}</p>
          <p>Feedback: {grade.feedback ?? "No feedback"}</p>
        </article>
      )}
    </section>
  );
}
