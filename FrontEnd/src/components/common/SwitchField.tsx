import {
  useId,
} from "react";

type SwitchFieldPropsMB = {
  label: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
  description?: string;
  disabled?: boolean;
  name?: string;
};

export default function SwitchFieldMB({
  label,
  checked,
  onChange,
  description,
  disabled = false,
  name,
}: SwitchFieldPropsMB) {
  const switchId = useId();

  const descriptionId =
    `${switchId}-description`;

  return (
    <div className="switch-field">
      <div className="switch-field-content">
        <label htmlFor={switchId}>
          {label}
        </label>

        {description && (
          <p
            id={descriptionId}
            className="form-helper"
          >
            {description}
          </p>
        )}
      </div>

      <label
        className="switch-control"
        htmlFor={switchId}
      >
        <input
          id={switchId}
          type="checkbox"
          name={name}
          role="switch"
          checked={checked}
          disabled={disabled}
          aria-checked={checked}
          aria-describedby={
            description ? descriptionId : undefined
          }
          onChange={(event) => {
            onChange(event.target.checked);
          }}
        />

        <span
          className="switch-slider"
          aria-hidden="true"
        />
      </label>
    </div>
  );
}