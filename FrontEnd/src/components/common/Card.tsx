import type { ReactNode } from "react";

type CardVariantMB =
  | "standard"
  | "elevated"
  | "interactive"
  | "statistic"
  | "panel";

type CardPropsMB = {
  title?: string;
  children: ReactNode;
  className?: string;
  variant?: CardVariantMB;
};

export default function CardMB({
  title,
  children,
  className = "",
  variant = "standard",
}: CardPropsMB) {
  const cardClassName = [
    "ui-card",
    `ui-card-${variant}`,
    className,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <section className={cardClassName}>
      {title && (
        <h2 className="ui-card-title">
          {title}
        </h2>
      )}

      {children}
    </section>
  );
}