import type { FormEvent } from "react";
import FeedbackEditorMB from "./FeedbackEditor";

type GradeFormPropsMB = {
  score: string;
  feedback: string;
  maxScore: number;
  isSubmitting: boolean;
  hasExistingGrade: boolean;
  onScoreChange: (value: string) => void;
  onFeedbackChange: (value: string) => void;
  onSubmit: (event: FormEvent<HTMLFormElement>) => void;
};

export default function GradeFormMB({
  score,
  feedback,
  maxScore,
  isSubmitting,
  hasExistingGrade,
  onScoreChange,
  onFeedbackChange,
  onSubmit,
}: GradeFormPropsMB) {
  return (
    <form
      className="instructor-form"
      onSubmit={onSubmit}
    >
      <section className="instructor-form-section">
        <div className="instructor-form-section-heading">
          <span>01</span>
          <div>
            <h2>
              {hasExistingGrade ? "Update grade" : "Grade submission"}
            </h2>

            <p>
              Enter a score between zero and {maxScore}.
            </p>
          </div>
        </div>

        <div className="instructor-form-field">
          <label htmlFor="submission-score">
            Score
          </label>

          <input
            id="submission-score"
            type="number"
            min="0"
            max={maxScore}
            step="0.01"
            value={score}
            onChange={(event) =>
              onScoreChange(event.target.value)
            }
            required
            disabled={isSubmitting}
          />
        </div>

        <FeedbackEditorMB
          value={feedback}
          onChange={onFeedbackChange}
          disabled={isSubmitting}
        />

        <button
          className="instructor-primary-action"
          type="submit"
          disabled={isSubmitting}
        >
          {isSubmitting
            ? "Saving..."
            : hasExistingGrade
              ? "Update grade"
              : "Save grade"}
        </button>
      </section>
    </form>
  );
}