
import {
  useId,
  type SelectHTMLAttributes,
} from "react";

import { ChevronDown } from "lucide-react";

import { cnMB } from "../../lib/cn";

type SelectOptionMB = {
  label: string;
  value: string;
};

type SelectPropsMB =
  SelectHTMLAttributes<HTMLSelectElement> & {
    label: string;
    options: SelectOptionMB[];
    error?: string;
    helperText?: string;
    placeholder?: string;
  };

export default function SelectMB({
  label,
  options,
  error,
  helperText,
  placeholder = "Select an option",
  id,
  className,
  ...props
}: SelectPropsMB) {
  const generatedIdMB = useId();

  const selectIdMB =
    id ??
    props.name ??
    `select-${generatedIdMB}`;

  const errorIdMB = `${selectIdMB}-error`;
  const helperIdMB = `${selectIdMB}-helper`;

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
        htmlFor={selectIdMB}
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

      <div className="relative">
        <select
          id={selectIdMB}
          {...props}
          className={cnMB(
            "min-h-11 w-full appearance-none rounded-lg border bg-background-soft py-2 ps-3.5 pe-10 text-sm text-text-primary",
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
        >
          <option value="">
            {placeholder}
          </option>

          {options.map((optionMB) => (
            <option
              key={optionMB.value}
              value={optionMB.value}
            >
              {optionMB.label}
            </option>
          ))}
        </select>

        <ChevronDown
          size={17}
          className="pointer-events-none absolute end-3 top-1/2 -translate-y-1/2 text-text-muted"
          aria-hidden="true"
        />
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
    </div>
  );
}
