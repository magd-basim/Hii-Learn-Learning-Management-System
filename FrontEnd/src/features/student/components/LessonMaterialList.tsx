import apiClientMB from "../../../lib/axios";
import type { LessonMaterialMB } from "../types/studentTypes";

type LessonMaterialListPropsMB = {
  materials: LessonMaterialMB[];
};

export default function LessonMaterialListMB({
  materials,
}: LessonMaterialListPropsMB) {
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

      <div className="data-list">
        {materials.map((material) => {
          const materialUrl = new URL(
            material.file_url,
            apiClientMB.defaults.baseURL ??
              window.location.origin,
          ).toString();

          return (
            <div className="data-card" key={material.id}>
              <div>
                <strong>{material.title}</strong>

                <p>
                  {material.file_type} ·{" "}
                  {(material.file_size / 1024).toFixed(1)} KB
                </p>
              </div>

              <a
                className="ui-button"
                href={materialUrl}
                target="_blank"
                rel="noreferrer"
              >
                Open material
              </a>
            </div>
          );
        })}
      </div>
    </section>
  );
}