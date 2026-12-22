import { useEffect, useState } from "react";

import type {
  SubmissionFileMB,
  StoredFileMB,
} from "../../student/types/studentTypes";

import {
  downloadSubmissionFileMB,
  getFileInformationMB,
} from "../api/instructorApi";

import { handleApiErrorMB } from "../../../lib/axios";

type SubmissionFileListPropsMB = {
  submissionId: number;
  files: SubmissionFileMB[];
};

export default function SubmissionFileListMB({
  submissionId,
  files,
}: SubmissionFileListPropsMB) {
  const [fileInformation, setFileInformation] = useState<
    Record<number, StoredFileMB>
  >({});

  const [error, setError] = useState("");
  const [downloadingFileId, setDownloadingFileId] =
    useState<number | null>(null);

  useEffect(() => {
    let isMountedMB = true;

    async function loadFileInformationMB() {
      setError("");

      const resultsMB = await Promise.all(
        files.map(async (submissionFileMB) => {
          try {
            const responseMB = await getFileInformationMB(
              submissionFileMB.file_id,
            );

            return {
              fileId: submissionFileMB.file_id,
              file: responseMB.file,
            };
          } catch {
            return null;
          }
        }),
      );

      if (!isMountedMB) {
        return;
      }

      const nextInformationMB: Record<number, StoredFileMB> = {};

      resultsMB.forEach((resultMB) => {
        if (resultMB) {
          nextInformationMB[resultMB.fileId] = resultMB.file;
        }
      });

      setFileInformation(nextInformationMB);
    }

    void loadFileInformationMB();

    return () => {
      isMountedMB = false;
    };
  }, [submissionId, files]);

  async function handleDownloadMB(fileId: number) {
    setError("");
    setDownloadingFileId(fileId);

    try {
      const blobMB = await downloadSubmissionFileMB(
        submissionId,
        fileId,
      );

      const fileMB = fileInformation[fileId];

      const fileNameMB =
        fileMB?.original_name ?? `submission-file-${fileId}`;

      const objectUrlMB = URL.createObjectURL(blobMB);
      const anchorMB = document.createElement("a");

      anchorMB.href = objectUrlMB;
      anchorMB.download = fileNameMB;

      document.body.appendChild(anchorMB);
      anchorMB.click();
      anchorMB.remove();

      URL.revokeObjectURL(objectUrlMB);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setDownloadingFileId(null);
    }
  }

  if (files.length === 0) {
    return (
      <p>No files were attached to this submission.</p>
    );
  }

  return (
    <section className="instructor-content-section">
      <h3>Attached files</h3>

      {error && (
        <p className="instructor-alert" role="alert">
          {error}
        </p>
      )}

      <div className="data-list">
        {files.map((submissionFileMB) => {
          const fileMB =
            fileInformation[submissionFileMB.file_id];

          return (
            <article
              className="data-card"
              key={submissionFileMB.id}
            >
              <strong>
                {fileMB?.original_name ??
                  `Attachment #${submissionFileMB.file_id}`}
              </strong>

              <p>
                {fileMB
                  ? `${fileMB.mime_type} · ${(
                      fileMB.file_size / 1024
                    ).toFixed(1)} KB`
                  : "File information is unavailable"}
              </p>

              <button
                type="button"
                disabled={downloadingFileId === submissionFileMB.file_id}
                onClick={() =>
                  void handleDownloadMB(submissionFileMB.file_id)
                }
              >
                {downloadingFileId === submissionFileMB.file_id
                  ? "Downloading..."
                  : "Download attachment"}
              </button>
            </article>
          );
        })}
      </div>
    </section>
  );
}