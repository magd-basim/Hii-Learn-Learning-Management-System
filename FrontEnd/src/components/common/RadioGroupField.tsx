
import { useId } from "react";

import { cnMB } from "../../lib/cn";

export type RadioOptionMB = {
  label: string;
  value: string;
  disabled?: boolean;
};

type RadioGroupFieldPropsMB = {
  label: string;
  name: string;
  options: RadioOptionMB[];
  value?: string;
  onChange: (value: string) => void;
  direction?: "horizontal" | "vertical";
  required?: boolean;
  disabled?: boolean;
  helperText?: string;
  error?: string;
  className?: string;
};

export default function RadioGroupFieldMB({
  label,
  name,
  options,
  value,
  onChange,
  direction = "vertical",
  required = false,
  disabled = false,
  helperText,
  error,
  className,
}: RadioGroupFieldPropsMB) {
  const generatedIdMB = useId();

  const helperIdMB = `${generatedIdMB}-helper`;
  const errorIdMB = `${generatedIdMB}-error`;

  const describedByMB = [
    helperText ? helperIdMB : undefined,
    error ? errorIdMB : undefined,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <fieldset
      disabled={disabled}
      className={cnMB(
        "flex min-w-0 flex-col gap-3",
        className,
      )}
      aria-describedby={describedByMB || undefined}
      aria-invalid={error ? true : undefined}
    >
      <legend className="text-sm font-medium text-text-secondary">
        {label}

        {required && (
          <span
            className="ms-1 text-danger"
            aria-hidden="true"
          >
            *
          </span>
        )}
      </legend>

      <div
        className={cnMB(
          "flex gap-3",
          direction === "horizontal"
            ? "flex-wrap"
            : "flex-col",
        )}
      >
        {options.map((optionMB, indexMB) => {
          const optionIdMB =
            `${generatedIdMB}-option-${indexMB}`;

          return (
            <label
              key={optionMB.value}
              htmlFor={optionIdMB}
              className={cnMB(
                "inline-flex min-h-10 cursor-pointer items-center gap-2.5 rounded-lg border border-border-subtle bg-surface px-3 py-2 text-sm text-text-secondary transition-colors",
                "hover:border-border-strong hover:bg-surface-hover",
                "has-[:checked]:border-brand-primary/60 has-[:checked]:bg-brand-primary-soft has-[:checked]:text-text-primary",
                "has-[:disabled]:cursor-not-allowed has-[:disabled]:opacity-50",
              )}
            >
              <input
                id={optionIdMB}
                type="radio"
                name={name}
                value={optionMB.value}
                checked={value === optionMB.value}
                required={required}
                disabled={
                  disabled || Boolean(optionMB.disabled)
                }
                onChange={() => onChange(optionMB.value)}
                className="size-4 shrink-0 accent-brand-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-border-focus"
              />

              <span>{optionMB.label}</span>
            </label>
          );
        })}
      </div>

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
    </fieldset>
  );
}
