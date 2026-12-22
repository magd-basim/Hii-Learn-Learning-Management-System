import { useEffect, useState, type FormEvent } from "react";
import { useParams } from "react-router-dom";
import axios from "axios";

import type {
  AssignmentMB,
  GradeMB,
  SubmissionMB,
} from "../types/instructorTypes";


import {
   getAssignmentDetailsMB,
  getSubmissionDetailsMB,
  getSubmissionGradeMB,
  gradeSubmissionMB,
  updateSubmissionGradeMB,
} from "../api/instructorApi";

import {
  getCurrentUserPermissionsMB,
} from "../../auth/api/authApi";

import SubmissionReviewPanelMB from "../components/SubmissionReviewPanel";
import GradeFormMB from "../components/GradeForm";

import { handleApiErrorMB } from "../../../lib/axios";

export default function GradingPageMB() {
  const { submissionId } = useParams<{
    submissionId: string;
  }>();

  const [submission, setSubmission] =
    useState<SubmissionMB | null>(null);

  const [assignment, setAssignment] =
    useState<AssignmentMB | null>(null);

  const [grade, setGrade] =
    useState<GradeMB | null>(null);

  const [score, setScore] = useState("0");
  const [feedback, setFeedback] = useState("");

  const [canGradeMB, setCanGradeMB] = useState(false);

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    let isMountedMB = true;

    async function loadSubmissionMB() {
      const normalizedSubmissionIdMB = Number(submissionId);

      if (
        !submissionId ||
        !Number.isInteger(normalizedSubmissionIdMB) ||
        normalizedSubmissionIdMB <= 0
      ) {
        setError("Invalid submission identifier.");
        setIsLoading(false);
        return;
      }

      setIsLoading(true);
      setError("");
      setSubmission(null);
      setAssignment(null);
      setGrade(null);
      setCanGradeMB(false);

      try {
        const submissionResponseMB =
          await getSubmissionDetailsMB(
            normalizedSubmissionIdMB,
          );

        const assignmentResponseMB =
          await getAssignmentDetailsMB(
            submissionResponseMB.assignment_id,
          );

        const permissionItemsMB =
          await getCurrentUserPermissionsMB(
            "course",
            assignmentResponseMB.course_id,
          );

        const hasGradingPermissionMB =
          permissionItemsMB.some(
            (permissionMB) =>
              permissionMB.code === "submission.grade",
          );

        if (!isMountedMB) {
          return;
        }

        setSubmission(submissionResponseMB);
        setAssignment(assignmentResponseMB);
        setCanGradeMB(hasGradingPermissionMB);

        if (!hasGradingPermissionMB) {
          return;
        }

        try {
          const gradeResponseMB =
            await getSubmissionGradeMB(
              normalizedSubmissionIdMB,
            );

          if (!isMountedMB) {
            return;
          }

          setGrade(gradeResponseMB);
          setScore(String(gradeResponseMB.score));
          setFeedback(gradeResponseMB.feedback ?? "");
        } catch (gradeErrorMB) {
          if (
            axios.isAxiosError(gradeErrorMB) &&
            gradeErrorMB.response?.status === 404
          ) {
            if (isMountedMB) {
              setGrade(null);
              setScore("0");
              setFeedback("");
            }
          } else {
            throw gradeErrorMB;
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

    if (!submission || !assignment || !submissionId) {
      return;
    }

    if (!canGradeMB) {
      setError(
        "You do not have permission to grade submissions in this course.",
      );
      return;
    }

    const normalizedScoreMB = Number(score);
    const maximumScoreMB = Number(assignment.max_score);

    if (
      !Number.isFinite(normalizedScoreMB) ||
      normalizedScoreMB < 0
    ) {
      setError("Enter a valid non-negative score.");
      return;
    }

    if (
      !Number.isFinite(maximumScoreMB) ||
      normalizedScoreMB > maximumScoreMB
    ) {
      setError(
        `The score cannot exceed ${assignment.max_score}.`,
      );
      return;
    }

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      const resultMB = grade
        ? await updateSubmissionGradeMB(
            grade.id,
            normalizedScoreMB,
            feedback,
          )
        : await gradeSubmissionMB(
            Number(submissionId),
            normalizedScoreMB,
            feedback,
          );

      setGrade(resultMB);
      setScore(String(resultMB.score));
      setFeedback(resultMB.feedback ?? "");

      setMessage(
        grade
          ? "Grade and feedback updated successfully."
          : "Submission graded successfully.",
      );
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) {
    return (
      <section className="instructor-page">
        <p>Loading submission...</p>
      </section>
    );
  }

  if (!submission || !assignment) {
    return (
      <section className="instructor-page">
        <div className="instructor-alert" role="alert">
          <div>
            <strong>Submission could not be loaded.</strong>
            <p>{error || "Submission or assignment not found."}</p>
          </div>
        </div>
      </section>
    );
  }

  return (
    <section className="instructor-page">
      <header className="instructor-page-heading">
        <div>
          <span className="instructor-eyebrow">
            ASSESSMENT WORKSPACE
          </span>

          <h1>Review submission</h1>

          <p>
            {assignment.title} · Submission #{submission.id}
          </p>
        </div>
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

      <article className="data-card">
        <h2>{assignment.title}</h2>

        <p>
          Maximum score: {assignment.max_score}
        </p>

        <p>
          Assignment status: {assignment.status}
        </p>

        {assignment.due_date && (
          <p>
            Due date:{" "}
            {new Date(
              assignment.due_date,
            ).toLocaleString()}
          </p>
        )}
      </article>

      <SubmissionReviewPanelMB
        submission={submission}
      />

      {!canGradeMB ? (
        <div className="instructor-alert" role="status">
          <div>
            <strong>View-only access</strong>
            <p>
              You can view this submission, but your current
              course permissions do not include
              `submission.grade`.
            </p>
          </div>
        </div>
      ) : (
        <GradeFormMB
          score={score}
          feedback={feedback}
          maxScore={Number(assignment.max_score)}
          isSubmitting={isSubmitting}
          hasExistingGrade={Boolean(grade)}
          onScoreChange={setScore}
          onFeedbackChange={setFeedback}
          onSubmit={handleGradeMB}
        />
      )}

      {grade && (
        <article className="data-card">
          <h2>Saved grade</h2>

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