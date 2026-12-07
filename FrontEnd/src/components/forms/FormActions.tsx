import type { ReactNode } from "react";

type FormActionsPropsMB = {
  children: ReactNode;
};

export default function FormActionsMB({
  children,
}: FormActionsPropsMB) {
  return (
    <div className="form-actions">
      {children}
    </div>
  );
}
