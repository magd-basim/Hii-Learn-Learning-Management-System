type FeaturePlaceholderPagePropsMB = {
  title: string;
};

export default function FeaturePlaceholderPageMB({
  title,
}: FeaturePlaceholderPagePropsMB) {
  return (
    <section className="page-section">
      <h1>{title}</h1>
      <p>This feature is scheduled for implementation.</p>
    </section>
  );
}
