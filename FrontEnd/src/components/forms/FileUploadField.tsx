import type { ChangeEvent } from "react";

type FileUploadFieldPropsMB = {
  label: string;
  accept?: string;
  multiple?: boolean;
  onFilesSelected: (files: File[]) => void;
};

export default function FileUploadFieldMB({
  label,
  accept,
  multiple = false,
  onFilesSelected,
}: FileUploadFieldPropsMB) {
  function handleChangeMB(
    event: ChangeEvent<HTMLInputElement>,
  ) {
    onFilesSelected(
      Array.from(event.target.files ?? []),
    );
  }

  return (
    <div className="form-control">
      <label>{label}</label>
      <input
        type="file"
        accept={accept}
        multiple={multiple}
        onChange={handleChangeMB}
      />
    </div>
  );
}
