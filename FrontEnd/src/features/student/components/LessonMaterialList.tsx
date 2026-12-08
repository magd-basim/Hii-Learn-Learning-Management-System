import { useState } from "react";

import type {
  LessonMaterialMB,
} from "../types/studentTypes";

import { handleApiErrorMB } from "../../../lib/axios";
import { downloadStoredFileMB } from "./downloadStoredFile";

type LessonMaterialListPropsMB = {
  materials: LessonMaterialMB[];
};

export default function LessonMaterialListMB({
  materials,
}: LessonMaterialListPropsMB) {
  const [downloadingId, setDownloadingId] =
    useState<number | null>(null);

  const [error, setError] = useState("");

  async function handleDownloadMaterialMB(
    material: LessonMaterialMB,
  ) {
    try {
      setDownloadingId(material.id);
      setError("");

      await downloadStoredFileMB(
        material.file_url,
        material.title,
      );
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setDownloadingId(null);
    }
  }

  if (materials.length === 0) {
    return (
      <p className="empty-state">
        No lesson materials available.
      </p>
    );
  }

  return (
    <section className="ui-card">
      <h3>Lesson materials</h3>

      {error && (
        <p className="form-error">
          {error}
        </p>
      )}

      <div className="data-list">
        {materials.map((material) => (
          <div
            className="data-card"
            key={material.id}
          >
            <div>
              <strong>{material.title}</strong>

              <p>
                {material.file_type} ·{" "}
                {(material.file_size / 1024).toFixed(1)} KB
              </p>
            </div>

            <button
              type="button"
              className="ui-button"
              disabled={downloadingId !== null}
              onClick={() =>
                void handleDownloadMaterialMB(material)
              }
            >
              {downloadingId === material.id
                ? "Downloading..."
                : "Download material"}
            </button>
          </div>
        ))}
      </div>
    </section>
  );
}