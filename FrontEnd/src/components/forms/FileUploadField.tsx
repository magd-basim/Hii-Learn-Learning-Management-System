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
  selectedFiles?: File[];
  onFilesSelected: (files: File[]) => void;
  onRemoveFile?: (index: number) => void;
};

function formatFileSizeMB(sizeMB: number): string {
  if (sizeMB < 1024) {
    return `${sizeMB} B`;
  }

  if (sizeMB < 1024 * 1024) {
    return `${(sizeMB / 1024).toFixed(1)} KB`;
  }

  return `${(sizeMB / (1024 * 1024)).toFixed(2)} MB`;
}

export default function FileUploadFieldMB({
  label,
  accept,
  multiple = false,
  required = false,
  disabled = false,
  helperText,
  error,
  selectedFiles = [],
  onFilesSelected,
  onRemoveFile,
}: FileUploadFieldPropsMB) {
  const inputIdMB = useId();

  const errorIdMB = `${inputIdMB}-error`;
  const helperIdMB = `${inputIdMB}-helper`;
  const selectedFilesIdMB = `${inputIdMB}-selected`;

  const describedByMB = [
    helperText ? helperIdMB : undefined,
    error ? errorIdMB : undefined,
    selectedFiles.length > 0 ? selectedFilesIdMB : undefined,
  ]
    .filter(Boolean)
    .join(" ");

  function handleChangeMB(
    event: ChangeEvent<HTMLInputElement>,
  ) {
    const filesMB = Array.from(
      event.currentTarget.files ?? [],
    );

    if (filesMB.length > 0) {
      onFilesSelected(filesMB);
    }

    // Allows selecting the same file again after removing it.
    event.currentTarget.value = "";
  }

  return (
    <div className="flex min-w-0 flex-col gap-2">
      <label
        htmlFor={inputIdMB}
        className="text-sm font-medium text-text-secondary"
      >
        {label}

        {required && (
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
        type="file"
        accept={accept}
        multiple={multiple}
        required={required && selectedFiles.length === 0}
        disabled={disabled}
        onChange={handleChangeMB}
        aria-describedby={describedByMB || undefined}
        aria-invalid={error ? true : undefined}
        className="block min-h-12 w-full min-w-0 rounded-xl border border-border bg-background px-3 py-2.5 text-sm text-text-secondary file:me-3 file:rounded-lg file:border-0 file:bg-brand-primary-soft file:px-3 file:py-2 file:text-sm file:font-semibold file:text-brand-secondary hover:file:bg-brand-primary/15 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-primary disabled:cursor-not-allowed disabled:opacity-50"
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

      {selectedFiles.length > 0 && (
        <div
          id={selectedFilesIdMB}
          className="mt-2 rounded-xl border border-border-subtle bg-surface p-3"
          aria-live="polite"
        >
          <div className="mb-3 flex items-center justify-between gap-3">
            <h3 className="text-sm font-semibold text-text-primary">
              Selected files
            </h3>

            <span className="text-xs text-text-muted">
              {selectedFiles.length}{" "}
              {selectedFiles.length === 1 ? "file" : "files"}
            </span>
          </div>

          <ul className="grid min-w-0 gap-2">
            {selectedFiles.map((fileMB, indexMB) => (
              <li
                key={`${fileMB.name}-${fileMB.size}-${fileMB.lastModified}`}
                className="flex min-w-0 flex-wrap items-center justify-between gap-3 rounded-lg border border-border-subtle bg-background-soft px-3 py-2"
              >
                <div className="min-w-0">
                  <p className="break-all text-sm font-medium text-text-primary">
                    {fileMB.name}
                  </p>

                  <p className="mt-0.5 text-xs text-text-muted">
                    {formatFileSizeMB(fileMB.size)}
                  </p>
                </div>

                {onRemoveFile && (
                  <button
                    type="button"
                    disabled={disabled}
                    onClick={() => onRemoveFile(indexMB)}
                    aria-label={`Remove ${fileMB.name}`}
                    className="shrink-0 rounded-md px-2 py-1 text-xs font-semibold text-danger transition-colors hover:bg-danger-bg focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-danger disabled:opacity-50"
                  >
                    Remove
                  </button>
                )}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}