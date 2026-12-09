import {
  useId,
  type TextareaHTMLAttributes,
} from "react";

type TextareaPropsMB =
  TextareaHTMLAttributes<HTMLTextAreaElement> & {
    label: string;
    error?: string;
    helperText?: string;
  };

export default function TextareaMB({
  label,
  error,
  helperText,
  id,
  ...props
}: TextareaPropsMB) {
  const generatedId = useId();

  const textareaId =
    id ??
    props.name ??
    `textarea-${generatedId}`;

  const errorId = `${textareaId}-error`;
  const helperId = `${textareaId}-helper`;

  const describedBy = [
    props["aria-describedby"],
    helperText ? helperId : undefined,
    error ? errorId : undefined,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <div className="form-control">
      <label htmlFor={textareaId}>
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

      <textarea
        id={textareaId}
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