
import type { ReactNode } from "react";

import { cnMB } from "../../lib/cn";

type PageHeaderPropsMB = {
  title: string;
  description?: string;
  actions?: ReactNode;
  className?: string;
};

export default function PageHeaderMB({
  title,
  description,
  actions,
  className,
}: PageHeaderPropsMB) {
  return (
    <header
      className={cnMB(
        "mb-6 flex min-w-0 flex-col gap-4 border-b border-border-subtle pb-5 sm:mb-8 sm:flex-row sm:items-center sm:justify-between",
        className,
      )}
    >
      <div className="min-w-0">
        <h1 className="text-2xl font-bold tracking-tight text-text-primary sm:text-3xl">
          {title}
        </h1>

        {description && (
          <p className="mt-2 max-w-3xl text-sm leading-relaxed text-text-muted sm:text-base">
            {description}
          </p>
        )}
      </div>

      {actions && (
        <div className="flex shrink-0 flex-wrap items-center gap-2">
          {actions}
        </div>
      )}
    </header>
  );
}
