import type { ReactNode } from "react";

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
  return (
    <section
      className="empty-state"
      aria-labelledby="empty-state-title"
      role="status"
    >
      <div className="empty-state-icon">
        <IconMB
          name={icon}
          size={32}
        />
      </div>

      <h2 id="empty-state-title">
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