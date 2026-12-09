import {
  useId,
  type InputHTMLAttributes,
} from "react";

type DateTimeFieldPropsMB =
  InputHTMLAttributes<HTMLInputElement> & {
    label: string;
    error?: string;
    helperText?: string;
  };

export default function DateTimeFieldMB({
  label,
  error,
  helperText,
  id,
  ...props
}: DateTimeFieldPropsMB) {
  const generatedId = useId();

  const fieldId =
    id ??
    props.name ??
    `datetime-${generatedId}`;

  const errorId = `${fieldId}-error`;
  const helperId = `${fieldId}-helper`;

  const describedBy = [
    props["aria-describedby"],
    helperText ? helperId : undefined,
    error ? errorId : undefined,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <div className="form-control">
      <label htmlFor={fieldId}>
        {label}

        {props.required && (
          <span
            className="form-required"
            aria-hidden="true"
          >
            *
          </span>
        )}
      </label>

      <input
        {...props}
        id={fieldId}
        type="datetime-local"
        aria-describedby={describedBy || undefined}
        aria-invalid={
          error ? true : props["aria-invalid"]
        }
      />

      {helperText && (
        <p
          id={helperId}
          className="form-helper"
        >
          {helperText}
        </p>
      )}

      {error && (
        <p
          id={errorId}
          className="form-error"
          role="alert"
        >
          {error}
        </p>
      )}
    </div>
  );
}