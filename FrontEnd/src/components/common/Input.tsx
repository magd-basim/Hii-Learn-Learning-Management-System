
import {
  useId,
  type InputHTMLAttributes,
} from "react";

import { cnMB } from "../../lib/cn";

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
  className,
  ...props
}: InputPropsMB) {
  const generatedIdMB = useId();

  const inputIdMB =
    id ??
    props.name ??
    `input-${generatedIdMB}`;

  const errorIdMB = `${inputIdMB}-error`;
  const helperIdMB = `${inputIdMB}-helper`;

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
        htmlFor={inputIdMB}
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

      <input
        id={inputIdMB}
        {...props}
        className={cnMB(
          "min-h-11 w-full rounded-lg border bg-background-soft px-3.5 text-sm text-text-primary",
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
