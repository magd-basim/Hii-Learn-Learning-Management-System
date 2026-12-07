import type { ReactNode } from "react";

type PageHeaderPropsMB = {
  title: string;
  description?: string;
  actions?: ReactNode;
};

export default function PageHeaderMB({
  title,
  description,
  actions,
}: PageHeaderPropsMB) {
  return (
    <header className="page-header">
      <div>
        <h1>{title}</h1>
        {description && <p>{description}</p>}
      </div>

      {actions && (
        <div className="page-header-actions">
          {actions}
        </div>
      )}
    </header>
  );
}
