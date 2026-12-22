
import {
  useId,
  type InputHTMLAttributes,
} from "react";

import { cnMB } from "../../lib/cn";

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
  className,
  ...props
}: CheckboxFieldPropsMB) {
  const generatedIdMB = useId();

  const inputIdMB =
    id ??
    props.name ??
    `checkbox-${generatedIdMB}`;

  const helperIdMB = `${inputIdMB}-helper`;
  const errorIdMB = `${inputIdMB}-error`;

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
        className="inline-flex w-fit cursor-pointer items-start gap-2.5 text-sm text-text-secondary"
      >
        <input
          {...props}
          id={inputIdMB}
          type="checkbox"
          className={cnMB(
            "mt-0.5 size-4 shrink-0 rounded border-border bg-background-soft text-brand-primary",
            "accent-brand-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-border-focus focus-visible:ring-offset-2 focus-visible:ring-offset-background",
            "disabled:cursor-not-allowed disabled:opacity-50",
            className,
          )}
          aria-describedby={describedByMB || undefined}
          aria-invalid={error ? true : undefined}
        />

        <span>
          {label}

          {props.required && (
            <span
              className="ms-1 text-danger"
              aria-hidden="true"
            >
              *
            </span>
          )}
        </span>
      </label>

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
