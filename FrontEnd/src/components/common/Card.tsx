
import type { HTMLAttributes, ReactNode } from "react";

import { cnMB } from "../../lib/cn";

type CardVariantMB =
  | "standard"
  | "elevated"
  | "interactive"
  | "statistic"
  | "panel";

type CardPropsMB = HTMLAttributes<HTMLElement> & {
  title?: string;
  children: ReactNode;
  variant?: CardVariantMB;
};

const cardVariantsMB: Record<CardVariantMB, string> = {
  standard:
    "border border-border-subtle bg-surface shadow-soft",

  elevated:
    "border border-border bg-surface-elevated shadow-card",

  interactive:
    "border border-border-subtle bg-surface transition-all duration-200 hover:-translate-y-0.5 hover:border-brand-primary/50 hover:shadow-card",

  statistic:
    "border border-border-subtle bg-surface",

  panel:
    "border border-border-subtle bg-background-soft",
};

export default function CardMB({
  title,
  children,
  variant = "standard",
  className,
  ...props
}: CardPropsMB) {
  return (
    <section
      {...props}
      className={cnMB(
        "min-w-0 rounded-xl p-5 sm:p-6",
        cardVariantsMB[variant],
        className,
      )}
    >
      {title && (
        <h2 className="mb-4 text-lg font-semibold leading-snug text-text-primary">
          {title}
        </h2>
      )}

      {children}
    </section>
  );
}
