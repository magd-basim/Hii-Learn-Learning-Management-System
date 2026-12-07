import type { ReactNode } from "react";

type PageContainerPropsMB = {
  children: ReactNode;
  className?: string;
};

export default function PageContainerMB({
  children,
  className = "",
}: PageContainerPropsMB) {
  return (
    <div className={`page-container ${className}`}>
      {children}
    </div>
  );
}
