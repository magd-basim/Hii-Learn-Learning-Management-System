import {
  useId,
  type InputHTMLAttributes,
} from "react";

type CheckboxFieldPropsMB =
  Omit<InputHTMLAttributes<HTMLInputElement>, "type"> & {
    label: string;
    helperText?: string;
    error?: string;
  };

export default function CheckboxFieldMB({
  label,
  helperText,
  error,
  id,
  ...props
}: CheckboxFieldPropsMB) {
  const generatedId = useId();

  const inputId =
    id ??
    props.name ??
    `checkbox-${generatedId}`;

  const helperId = `${inputId}-helper`;
  const errorId = `${inputId}-error`;

  const describedBy = [
    props["aria-describedby"],
    helperText ? helperId : undefined,
    error ? errorId : undefined,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <div className="checkbox-field">
      <label htmlFor={inputId}>
        <input
          {...props}
          id={inputId}
          type="checkbox"
          aria-describedby={describedBy || undefined}
          aria-invalid={error ? true : undefined}
        />

        <span className="checkbox-label">
          {label}

          {props.required && (
            <span
              className="form-required"
              aria-hidden="true"
            >
              *
            </span>
          )}
        </span>
      </label>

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