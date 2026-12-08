import {
  useState,
  type FormEvent,
  type ChangeEvent,
} from "react";

import {
  Link,
  useNavigate,
  useParams,
} from "react-router-dom";

import {
  submitAssignmentMB,
  uploadSubmissionFileMB,
} from "../api/studentApi";

import { handleApiErrorMB } from "../../../lib/axios";

export default function SubmitAssignmentPageMB() {
  const { assignmentId } = useParams<{
    assignmentId: string;
  }>();

  const navigate = useNavigate();

  const [textAnswer, setTextAnswer] = useState("");
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  function handleFileSelectionMB(
    event: ChangeEvent<HTMLInputElement>,
  ) {
    setSelectedFiles(
      Array.from(event.target.files ?? []),
    );
  }

  async function handleSubmitAssignmentMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (
      !assignmentId ||
      !Number.isInteger(Number(assignmentId)) ||
      Number(assignmentId) <= 0
    ) {
      setError("Invalid assignment identifier.");
      return;
    }

    if (!textAnswer.trim() && selectedFiles.length === 0) {
      setError(
        "Enter an answer or select at least one file.",
      );
      return;
    }

    setError("");
    setIsSubmitting(true);

    try {
      const uploadedFiles = await Promise.all(
        selectedFiles.map((file) =>
          uploadSubmissionFileMB(file),
        ),
      );

      const fileIds = uploadedFiles.map(
        (uploadedFile) => uploadedFile.file.id,
      );

      await submitAssignmentMB(
        Number(assignmentId),
        {
          text_answer: textAnswer.trim() || null,
          file_ids: fileIds,
        },
      );

      navigate(
        `/student/assignments/${assignmentId}`,
        {
          replace: true,
        },
      );
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <section className="page-section">
      <h1>Submit Assignment</h1>

      {error && (
        <p className="form-error">
          {error}
        </p>
      )}

      <form
        className="data-form"
        onSubmit={handleSubmitAssignmentMB}
      >
        <label htmlFor="text-answer">
          Text answer
        </label>

        <textarea
          id="text-answer"
          value={textAnswer}
          onChange={(event) =>
            setTextAnswer(event.target.value)
          }
          maxLength={50000}
          rows={10}
          placeholder="Write your answer here..."
        />

        <label htmlFor="submission-files">
          Attach files
        </label>

        <input
          id="submission-files"
          type="file"
          multiple
          onChange={handleFileSelectionMB}
        />

        {selectedFiles.length > 0 && (
          <div className="data-card">
            <h2>Selected files</h2>

            <ul>
              {selectedFiles.map((file, index) => (
                <li key={`${file.name}-${index}`}>
                  {file.name} (
                  {Math.ceil(file.size / 1024)} KB)
                </li>
              ))}
            </ul>
          </div>
        )}

        <button
          type="submit"
          disabled={isSubmitting}
        >
          {isSubmitting
            ? "Uploading and submitting..."
            : "Submit assignment"}
        </button>

        <Link
          to={`/student/assignments/${assignmentId}`}
        >
          Cancel
        </Link>
      </form>
    </section>
  );
}