import {
  useId,
  type ChangeEvent,
} from "react";

type FileUploadFieldPropsMB = {
  label: string;
  accept?: string;
  multiple?: boolean;
  required?: boolean;
  disabled?: boolean;
  helperText?: string;
  error?: string;
  onFilesSelected: (files: File[]) => void;
};

export default function FileUploadFieldMB({
  label,
  accept,
  multiple = false,
  required = false,
  disabled = false,
  helperText,
  error,
  onFilesSelected,
}: FileUploadFieldPropsMB) {
  const inputId = useId();

  const errorId = `${inputId}-error`;
  const helperId = `${inputId}-helper`;

  const describedBy = [
    helperText ? helperId : undefined,
    error ? errorId : undefined,
  ]
    .filter(Boolean)
    .join(" ");

  function handleChangeMB(
    event: ChangeEvent<HTMLInputElement>,
  ) {
    const selectedFiles = Array.from(
      event.target.files ?? [],
    );

    onFilesSelected(selectedFiles);
  }

  return (
    <div className="form-control file-upload-field">
      <label htmlFor={inputId}>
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

      <input
        id={inputId}
        type="file"
        accept={accept}
        multiple={multiple}
        required={required}
        disabled={disabled}
        onChange={handleChangeMB}
        aria-describedby={describedBy || undefined}
        aria-invalid={error ? true : undefined}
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