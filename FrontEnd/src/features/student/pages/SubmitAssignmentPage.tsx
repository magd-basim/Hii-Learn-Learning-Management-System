import {
  useState,
  type FormEvent,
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

import FileUploadFieldMB from "../../../components/forms/FileUploadField";
import ButtonMB from "../../../components/common/Button";
import CardMB from "../../../components/common/Card";
import PageContainerMB from "../../../components/common/PageContainer";
import PageHeaderMB from "../../../components/common/PageHeader";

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

  function handleFilesSelectedMB(filesMB: File[]) {
    setSelectedFiles((currentMB) => {
      const mergedFilesMB = [...currentMB, ...filesMB];

      const uniqueFilesMB = new Map<string, File>();

      for (const fileMB of mergedFilesMB) {
        const keyMB = [
          fileMB.name,
          fileMB.size,
          fileMB.lastModified,
        ].join(":");

        uniqueFilesMB.set(keyMB, fileMB);
      }

      return Array.from(uniqueFilesMB.values());
    });
  }

  function handleRemoveFileMB(indexMB: number) {
    setSelectedFiles((currentMB) =>
      currentMB.filter((_, currentIndexMB) => currentIndexMB !== indexMB),
    );
  }

  async function handleSubmitAssignmentMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (isSubmitting) {
      return;
    }

    if (
      !assignmentId ||
      !Number.isInteger(Number(assignmentId)) ||
      Number(assignmentId) <= 0
    ) {
      setError("Invalid assignment identifier.");
      return;
    }

    if (!textAnswer.trim() && selectedFiles.length === 0) {
      setError("Enter an answer or select at least one file.");
      return;
    }

    setError("");
    setIsSubmitting(true);

    try {
      const uploadedFilesMB = await Promise.all(
        selectedFiles.map((fileMB) =>
          uploadSubmissionFileMB(fileMB),
        ),
      );

      const fileIdsMB = uploadedFilesMB.map(
        (uploadedFileMB) => uploadedFileMB.file.id,
      );

      await submitAssignmentMB(
        Number(assignmentId),
        {
          text_answer: textAnswer.trim() || null,
          file_ids: fileIdsMB,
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
    <PageContainerMB className="max-w-4xl">
      <PageHeaderMB
        title="Submit assignment"
        description="Write your answer, attach any required files, and submit your work."
        actions={
          <Link
            to={`/student/assignments/${assignmentId ?? ""}`}
            className="inline-flex min-h-10 items-center justify-center rounded-lg border border-border bg-surface px-4 py-2 text-sm font-semibold text-text-secondary transition-colors hover:bg-surface-hover hover:text-text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-primary"
          >
            Cancel
          </Link>
        }
      />

      {error && (
        <div
          className="mb-5 rounded-xl border border-danger/30 bg-danger-bg/40 p-4 text-sm leading-6 text-danger"
          role="alert"
        >
          {error}
        </div>
      )}

      <CardMB>
        <form
          className="space-y-6"
          onSubmit={handleSubmitAssignmentMB}
        >
          <div className="flex min-w-0 flex-col gap-2">
            <label
              htmlFor="text-answer"
              className="text-sm font-medium text-text-secondary"
            >
              Text answer
            </label>

            <textarea
              id="text-answer"
              name="text_answer"
              value={textAnswer}
              onChange={(event) =>
                setTextAnswer(event.currentTarget.value)
              }
              maxLength={50000}
              rows={10}
              placeholder="Write your answer here..."
              className="min-h-48 w-full min-w-0 resize-y rounded-xl border border-border bg-background-soft px-4 py-3 text-sm leading-7 text-text-primary placeholder:text-text-muted focus:border-border-focus focus:outline-none focus:ring-2 focus:ring-brand-primary/15"
            />
          </div>

          <FileUploadFieldMB
            label="Attachments"
            multiple
            disabled={isSubmitting}
            helperText="You can select multiple files and remove any attachment before submitting."
            selectedFiles={selectedFiles}
            onFilesSelected={handleFilesSelectedMB}
            onRemoveFile={handleRemoveFileMB}
          />

          <div className="flex flex-wrap items-center justify-end gap-3 border-t border-border-subtle pt-5">
            <Link
              to={`/student/assignments/${assignmentId ?? ""}`}
              className="inline-flex min-h-10 items-center justify-center rounded-lg px-4 py-2 text-sm font-semibold text-text-secondary transition-colors hover:bg-surface-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-primary"
            >
              Cancel
            </Link>

            <ButtonMB
              type="submit"
              disabled={
                !textAnswer.trim() && selectedFiles.length === 0
              }
              isLoading={isSubmitting}
              loadingText="Uploading and submitting..."
            >
              Submit assignment
            </ButtonMB>
          </div>
        </form>
      </CardMB>
    </PageContainerMB>
  );
}