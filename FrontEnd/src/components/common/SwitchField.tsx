
import { useId } from "react";

import { cnMB } from "../../lib/cn";

type SwitchFieldPropsMB = {
  label: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
  description?: string;
  disabled?: boolean;
  name?: string;
  className?: string;
};

export default function SwitchFieldMB({
  label,
  checked,
  onChange,
  description,
  disabled = false,
  name,
  className,
}: SwitchFieldPropsMB) {
  const switchIdMB = useId();

  const descriptionIdMB =
    `${switchIdMB}-description`;

  return (
    <div
      className={cnMB(
        "flex min-w-0 items-center justify-between gap-4 rounded-xl border border-border-subtle bg-surface p-4",
        className,
      )}
    >
      <div className="min-w-0 flex-1">
        <label
          htmlFor={switchIdMB}
          className={cnMB(
            "block cursor-pointer text-sm font-medium text-text-primary",
            disabled && "cursor-not-allowed opacity-50",
          )}
        >
          {label}
        </label>

        {description && (
          <p
            id={descriptionIdMB}
            className="mt-1 text-xs leading-relaxed text-text-muted"
          >
            {description}
          </p>
        )}
      </div>

      <label
        className="relative inline-flex shrink-0 cursor-pointer items-center"
        htmlFor={switchIdMB}
      >
        <input
          id={switchIdMB}
          type="checkbox"
          name={name}
          role="switch"
          checked={checked}
          disabled={disabled}
          aria-checked={checked}
          aria-describedby={
            description ? descriptionIdMB : undefined
          }
          onChange={(eventMB) => {
            onChange(eventMB.target.checked);
          }}
          className="peer sr-only"
        />

        <span
          aria-hidden="true"
          className={cnMB(
            "relative h-6 w-11 rounded-full border border-border bg-surface-elevated transition-colors",
            "after:absolute after:start-0.5 after:top-0.5 after:size-4.5 after:rounded-full after:bg-text-muted after:transition-transform after:content-['']",
            "peer-checked:border-brand-primary peer-checked:bg-brand-primary peer-checked:after:translate-x-5 peer-checked:after:bg-white",
            "peer-focus-visible:outline-none peer-focus-visible:ring-2 peer-focus-visible:ring-border-focus peer-focus-visible:ring-offset-2 peer-focus-visible:ring-offset-background",
            "peer-disabled:cursor-not-allowed peer-disabled:opacity-50",
          )}
        />
      </label>
    </div>
  );
}
