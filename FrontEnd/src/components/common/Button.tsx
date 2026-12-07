import type { ButtonHTMLAttributes, ReactNode } from "react";

type ButtonPropsMB = ButtonHTMLAttributes<HTMLButtonElement> & {
  children: ReactNode;
  variant?: "primary" | "secondary" | "danger";
  isLoading?: boolean;
};

export default function ButtonMB({
  children,
  variant = "primary",
  isLoading = false,
  disabled,
  ...props
}: ButtonPropsMB) {
  return (
    <button
      {...props}
      className={`ui-button ui-button-${variant} ${props.className ?? ""}`}
      disabled={disabled || isLoading}
    >
      {isLoading ? "Please wait..." : children}
    </button>
  );
}
