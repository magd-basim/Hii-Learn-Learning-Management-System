import {
  useId,
  type ReactNode,
} from "react";

type FormFieldPropsMB = {
  label: string;
  htmlFor: string;
  error?: string;
  helperText?: string;
  required?: boolean;
  children: ReactNode;
};

export default function FormFieldMB({
  label,
  htmlFor,
  error,
  helperText,
  required = false,
  children,
}: FormFieldPropsMB) {
  const fieldId = useId();

  const errorId = `${fieldId}-error`;
  const helperId = `${fieldId}-helper`;

  return (
    <div className="form-control">
      <label htmlFor={htmlFor}>
        {label}

        {required && (
          <span
            className="form-required"
            aria-hidden="true"
          >
            *
          </span>
        )}
      </label>

      {children}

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
          aria-live="polite"
        >
          {error}
        </p>
      )}
    </div>
  );
}