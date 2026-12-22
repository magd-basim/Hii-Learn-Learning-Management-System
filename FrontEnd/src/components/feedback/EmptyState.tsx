
import { useId, type ReactNode } from "react";

import IconMB, {
  type IconNameMB,
} from "../common/Icon";

type EmptyStatePropsMB = {
  title: string;
  description?: string;
  icon?: IconNameMB;
  action?: ReactNode;
};

export default function EmptyStateMB({
  title,
  description,
  icon = "inbox",
  action,
}: EmptyStatePropsMB) {
  const titleId = useId();

  return (
    <section
      className="flex flex-col items-center justify-center rounded-2xl border border-dashed border-border-strong bg-surface px-5 py-12 text-center sm:px-8"
      aria-labelledby={titleId}
      role="status"
    >
      <div className="mb-5 grid size-16 place-items-center rounded-2xl border border-brand-primary/20 bg-brand-primary-soft text-brand-secondary shadow-soft">
        <IconMB
          name={icon}
          size={30}
        />
      </div>

      <h2
        id={titleId}
        className="text-lg font-bold text-text-primary"
      >
        {title}
      </h2>

      {description && (
        <p className="mt-2 max-w-xl text-sm leading-7 text-text-secondary">
          {description}
        </p>
      )}

      {action && (
        <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
          {action}
        </div>
      )}
    </section>
  );
}
