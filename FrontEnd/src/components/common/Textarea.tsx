import type { TextareaHTMLAttributes } from "react";

type TextareaPropsMB =
  TextareaHTMLAttributes<HTMLTextAreaElement> & {
    label: string;
    error?: string;
  };

export default function TextareaMB({
  label,
  error,
  id,
  ...props
}: TextareaPropsMB) {
  const textareaId = id ?? props.name;

  return (
    <div className="form-control">
      <label htmlFor={textareaId}>{label}</label>
      <textarea
        id={textareaId}
        {...props}
        aria-invalid={Boolean(error)}
      />
      {error && <p className="form-error">{error}</p>}
    </div>
  );
}
