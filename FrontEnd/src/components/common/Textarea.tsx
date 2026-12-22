
import {
  useId,
  type TextareaHTMLAttributes,
} from "react";

import { cnMB } from "../../lib/cn";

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
  className,
  ...props
}: TextareaPropsMB) {
  const generatedIdMB = useId();

  const textareaIdMB =
    id ??
    props.name ??
    `textarea-${generatedIdMB}`;

  const errorIdMB = `${textareaIdMB}-error`;
  const helperIdMB = `${textareaIdMB}-helper`;

  const describedByMB = [
    props["aria-describedby"],
    helperText ? helperIdMB : undefined,
    error ? errorIdMB : undefined,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <div className="flex min-w-0 flex-col gap-2">
      <label
        htmlFor={textareaIdMB}
        className="text-sm font-medium text-text-secondary"
      >
        {label}

        {props.required && (
          <span
            className="ms-1 text-danger"
            aria-hidden="true"
          >
            *
          </span>
        )}
      </label>

      <textarea
        id={textareaIdMB}
        {...props}
        className={cnMB(
          "min-h-28 w-full resize-y rounded-lg border bg-background-soft px-3.5 py-3 text-sm leading-relaxed text-text-primary",
          "placeholder:text-text-muted",
          "transition-colors duration-200",
          "focus:border-border-focus focus:outline-none focus:ring-2 focus:ring-brand-primary/15",
          "disabled:cursor-not-allowed disabled:opacity-50",
          error
            ? "border-danger focus:border-danger focus:ring-danger/15"
            : "border-border hover:border-border-strong",
          className,
        )}
        aria-describedby={describedByMB || undefined}
        aria-invalid={
          error ? true : props["aria-invalid"]
        }
      />

      {helperText && (
        <p
          id={helperIdMB}
          className="text-xs leading-relaxed text-text-muted"
        >
          {helperText}
        </p>
      )}

      {error && (
        <p
          id={errorIdMB}
          className="text-xs leading-relaxed text-danger"
          role="alert"
        >
          {error}
        </p>
      )}
    </div>
  );
}
