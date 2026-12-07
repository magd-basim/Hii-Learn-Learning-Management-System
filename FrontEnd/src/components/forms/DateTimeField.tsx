import type { InputHTMLAttributes } from "react";

type DateTimeFieldPropsMB =
  InputHTMLAttributes<HTMLInputElement> & {
    label: string;
    error?: string;
  };

export default function DateTimeFieldMB({
  label,
  error,
  id,
  ...props
}: DateTimeFieldPropsMB) {
  const fieldId = id ?? props.name;

  return (
    <div className="form-control">
      <label htmlFor={fieldId}>{label}</label>
      <input
        id={fieldId}
        type="datetime-local"
        {...props}
        aria-invalid={Boolean(error)}
      />
      {error && <p className="form-error">{error}</p>}
    </div>
  );
}
