import { useState } from "react";

import {
  completeLessonMB,
  markLessonIncompleteMB,
} from "../api/studentApi";

import type {
  LessonProgressMB,
} from "../types/studentTypes";

import { handleApiErrorMB } from "../../../lib/axios";

type LessonCompletionButtonPropsMB = {
  lessonId: number;
  isCompleted: boolean;
  onCompletionChange: (
    progress: LessonProgressMB,
  ) => void;
};

export default function LessonCompletionButtonMB({
  lessonId,
  isCompleted,
  onCompletionChange,
}: LessonCompletionButtonPropsMB) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleToggleCompletionMB() {
    setLoading(true);
    setError("");

    try {
      const updatedProgress = isCompleted
        ? await markLessonIncompleteMB(lessonId)
        : await completeLessonMB(lessonId);

      onCompletionChange(updatedProgress);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <button
        type="button"
        className="ui-button"
        disabled={loading}
        onClick={handleToggleCompletionMB}
      >
        {loading
          ? "Saving..."
          : isCompleted
            ? "Mark as incomplete"
            : "Mark as completed"}
      </button>

      {error && (
        <p className="form-error">{error}</p>
      )}
    </div>
  );
}