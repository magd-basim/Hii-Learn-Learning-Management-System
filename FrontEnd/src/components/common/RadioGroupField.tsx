import { useId } from "react";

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
}: RadioGroupFieldPropsMB) {
  const generatedId = useId();

  const helperId = `${generatedId}-helper`;
  const errorId = `${generatedId}-error`;

  const describedBy = [
    helperText ? helperId : undefined,
    error ? errorId : undefined,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <fieldset
      className="radio-group-field"
      disabled={disabled}
      aria-describedby={describedBy || undefined}
      aria-invalid={error ? true : undefined}
    >
      <legend>
        {label}

        {required && (
          <span
            className="form-required"
            aria-hidden="true"
          >
            *
          </span>
        )}
      </legend>

      <div
        className={`radio-options radio-${direction}`}
      >
        {options.map((option, index) => {
          const optionId =
            `${generatedId}-option-${index}`;

          return (
            <label
              key={option.value}
              htmlFor={optionId}
              className="radio-option"
            >
              <input
                id={optionId}
                type="radio"
                name={name}
                value={option.value}
                checked={value === option.value}
                required={required}
                disabled={
                  disabled || Boolean(option.disabled)
                }
                onChange={() => {
                  onChange(option.value);
                }}
              />

              <span>{option.label}</span>
            </label>
          );
        })}
      </div>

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
    </fieldset>
  );
}