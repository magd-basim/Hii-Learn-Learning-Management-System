import type { InputHTMLAttributes } from "react";

type InputPropsMB = InputHTMLAttributes<HTMLInputElement> & {
  label: string;
  error?: string;
};

export default function InputMB({
  label,
  error,
  id,
  ...props
}: InputPropsMB) {
  const inputId = id ?? props.name;

  return (
    <div className="form-control">
      <label htmlFor={inputId}>{label}</label>
      <input id={inputId} {...props} aria-invalid={Boolean(error)} />
      {error && <p className="form-error">{error}</p>}
    </div>
  );
}
