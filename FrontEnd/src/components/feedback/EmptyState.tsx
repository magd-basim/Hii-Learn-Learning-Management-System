type EmptyStatePropsMB = {
  title: string;
  description?: string;
};

export default function EmptyStateMB({
  title,
  description,
}: EmptyStatePropsMB) {
  return (
    <div className="empty-state">
      <h2>{title}</h2>
      {description && <p>{description}</p>}
    </div>
  );
}
