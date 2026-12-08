import { useState } from "react";
import {
  completeLessonMB,
  markLessonIncompleteMB,
} from "../api/studentApi";
import { handleApiErrorMB } from "../../../lib/axios";

type LessonCompletionButtonPropsMB = {
  lessonId: number;
  isCompleted: boolean;
  onCompletionChange: (completed: boolean) => void;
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
      if (isCompleted) {
        await markLessonIncompleteMB(lessonId);
        onCompletionChange(false);
      } else {
        await completeLessonMB(lessonId);
        onCompletionChange(true);
      }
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

      {error && <p className="form-error">{error}</p>}
    </div>
  );
}