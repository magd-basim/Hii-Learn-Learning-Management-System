import {
  useId,
  type InputHTMLAttributes,
} from "react";

type InputPropsMB =
  InputHTMLAttributes<HTMLInputElement> & {
    label: string;
    error?: string;
    helperText?: string;
  };

export default function InputMB({
  label,
  error,
  helperText,
  id,
  ...props
}: InputPropsMB) {
  const generatedId = useId();

  const inputId =
    id ??
    props.name ??
    `input-${generatedId}`;

  const errorId = `${inputId}-error`;
  const helperId = `${inputId}-helper`;

  const describedBy = [
    props["aria-describedby"],
    helperText ? helperId : undefined,
    error ? errorId : undefined,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <div className="form-control">
      <label htmlFor={inputId}>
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
        id={inputId}
        {...props}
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