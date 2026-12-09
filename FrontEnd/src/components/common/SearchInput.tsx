import {
  useId,
  type ChangeEvent,
} from "react";

import IconMB from "./Icon";

type SearchInputPropsMB = {
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  label?: string;
  disabled?: boolean;
};

export default function SearchInputMB({
  value,
  onChange,
  placeholder = "Search...",
  label = "Search",
  disabled = false,
}: SearchInputPropsMB) {
  const inputId = useId();

  function handleChangeMB(
    event: ChangeEvent<HTMLInputElement>
  ) {
    onChange(event.target.value);
  }

  return (
    <div className="search-field">
      <label
        className="visually-hidden"
        htmlFor={inputId}
      >
        {label}
      </label>

      <IconMB
        name="search"
        size={18}
      />

      <input
        id={inputId}
        type="search"
        className="search-input"
        value={value}
        onChange={handleChangeMB}
        placeholder={placeholder}
        disabled={disabled}
      />
    </div>
  );
}