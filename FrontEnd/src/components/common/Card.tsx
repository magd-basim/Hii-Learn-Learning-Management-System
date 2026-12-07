import type { ReactNode } from "react";

type CardPropsMB = {
  title?: string;
  children: ReactNode;
  className?: string;
};

export default function CardMB({
  title,
  children,
  className = "",
}: CardPropsMB) {
  return (
    <section className={`ui-card ${className}`}>
      {title && <h2 className="ui-card-title">{title}</h2>}
      {children}
    </section>
  );
}
