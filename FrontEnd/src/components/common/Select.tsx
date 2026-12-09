import {
  useId,
  type SelectHTMLAttributes,
} from "react";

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
  ...props
}: SelectPropsMB) {
  const generatedId = useId();

  const selectId =
    id ??
    props.name ??
    `select-${generatedId}`;

  const errorId = `${selectId}-error`;
  const helperId = `${selectId}-helper`;

  const describedBy = [
    props["aria-describedby"],
    helperText ? helperId : undefined,
    error ? errorId : undefined,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <div className="form-control">
      <label htmlFor={selectId}>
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

      <select
        id={selectId}
        {...props}
        aria-describedby={describedBy || undefined}
        aria-invalid={
          error ? true : props["aria-invalid"]
        }
      >
        <option value="">
          {placeholder}
        </option>

        {options.map((option) => (
          <option
            key={option.value}
            value={option.value}
          >
            {option.label}
          </option>
        ))}
      </select>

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