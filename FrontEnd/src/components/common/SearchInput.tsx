
import {
  useId,
  type ChangeEvent,
} from "react";

import { Search, X } from "lucide-react";

import { cnMB } from "../../lib/cn";

type SearchInputPropsMB = {
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  label?: string;
  disabled?: boolean;
  className?: string;
};

export default function SearchInputMB({
  value,
  onChange,
  placeholder = "Search...",
  label = "Search",
  disabled = false,
  className,
}: SearchInputPropsMB) {
  const inputIdMB = useId();

  function handleChangeMB(
    eventMB: ChangeEvent<HTMLInputElement>,
  ) {
    onChange(eventMB.target.value);
  }

  function handleClearMB() {
    onChange("");
  }

  return (
    <div
      className={cnMB(
        "relative flex min-w-0 items-center",
        className,
      )}
    >
      <label
        className="sr-only"
        htmlFor={inputIdMB}
      >
        {label}
      </label>

      <Search
        size={18}
        className="pointer-events-none absolute start-3.5 text-text-muted"
        aria-hidden="true"
      />

      <input
        id={inputIdMB}
        type="search"
        value={value}
        onChange={handleChangeMB}
        placeholder={placeholder}
        disabled={disabled}
        className={cnMB(
          "min-h-11 w-full rounded-lg border border-border bg-background-soft ps-10 pe-10 text-sm text-text-primary",
          "placeholder:text-text-muted",
          "transition-colors focus:border-border-focus focus:outline-none focus:ring-2 focus:ring-brand-primary/15",
          "disabled:cursor-not-allowed disabled:opacity-50",
          "[&::-webkit-search-cancel-button]:hidden",
        )}
      />

      {value && !disabled && (
        <button
          type="button"
          onClick={handleClearMB}
          className="absolute end-2 inline-flex size-7 items-center justify-center rounded-md text-text-muted transition-colors hover:bg-surface-hover hover:text-text-primary"
          aria-label="Clear search"
        >
          <X size={15} aria-hidden="true" />
        </button>
      )}
    </div>
  );
}
