import type { ReactNode } from "react";

type FormFieldPropsMB = {
  label: string;
  htmlFor: string;
  error?: string;
  children: ReactNode;
};

export default function FormFieldMB({
  label,
  htmlFor,
  error,
  children,
}: FormFieldPropsMB) {
  return (
    <div className="form-control">
      <label htmlFor={htmlFor}>{label}</label>
      {children}
      {error && <p className="form-error">{error}</p>}
    </div>
  );
}
