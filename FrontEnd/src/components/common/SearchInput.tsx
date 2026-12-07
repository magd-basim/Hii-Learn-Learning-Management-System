import type { ChangeEvent } from "react";

type SearchInputPropsMB = {
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
};

export default function SearchInputMB({
  value,
  onChange,
  placeholder = "Search...",
}: SearchInputPropsMB) {
  function handleChangeMB(event: ChangeEvent<HTMLInputElement>) {
    onChange(event.target.value);
  }

  return (
    <input
      type="search"
      className="search-input"
      value={value}
      onChange={handleChangeMB}
      placeholder={placeholder}
      aria-label="Search"
    />
  );
}
