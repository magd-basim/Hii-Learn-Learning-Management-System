export type LessonMaterialMB = {
  id: number;
  lesson_id: number;
  title: string;
  file_url: string;
  file_type: string;
  file_size: number;
  created_at: string;
};

type LessonMaterialListPropsMB = {
  materials: LessonMaterialMB[];
};

export default function LessonMaterialListMB({
  materials,
}: LessonMaterialListPropsMB) {
  if (materials.length === 0) {
    return <p className="empty-state">No lesson materials available.</p>;
  }

  return (
    <section className="ui-card">
      <h3>Lesson materials</h3>

      <div className="data-list">
        {materials.map((material) => (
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
              href={material.file_url}
              target="_blank"
              rel="noreferrer"
            >
              Open material
            </a>
          </div>
        ))}
      </div>
    </section>
  );
}