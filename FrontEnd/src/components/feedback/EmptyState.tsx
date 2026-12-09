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
      className="empty-state"
      aria-labelledby={titleId}
      role="status"
    >
      <div className="empty-state-icon">
        <IconMB
          name={icon}
          size={32}
        />
      </div>

      <h2 id={titleId}>
        {title}
      </h2>

      {description && (
        <p>{description}</p>
      )}

      {action && (
        <div className="empty-state-action">
          {action}
        </div>
      )}
    </section>
  );
}