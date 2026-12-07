import type { SelectHTMLAttributes } from "react";

type SelectOptionMB = {
  label: string;
  value: string;
};

type SelectPropsMB = SelectHTMLAttributes<HTMLSelectElement> & {
  label: string;
  options: SelectOptionMB[];
  error?: string;
};

export default function SelectMB({
  label,
  options,
  error,
  id,
  ...props
}: SelectPropsMB) {
  const selectId = id ?? props.name;

  return (
    <div className="form-control">
      <label htmlFor={selectId}>{label}</label>
      <select
        id={selectId}
        {...props}
        aria-invalid={Boolean(error)}
      >
        <option value="">Select an option</option>
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
      {error && <p className="form-error">{error}</p>}
    </div>
  );
}
