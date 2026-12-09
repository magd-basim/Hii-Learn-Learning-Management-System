import type {
  ButtonHTMLAttributes,
  ReactNode,
} from "react";

type ButtonVariantMB =
  | "primary"
  | "secondary"
  | "outline"
  | "ghost"
  | "danger"
  | "link";

type ButtonPropsMB =
  ButtonHTMLAttributes<HTMLButtonElement> & {
    children: ReactNode;
    variant?: ButtonVariantMB;
    isLoading?: boolean;
    loadingText?: string;
  };

export default function ButtonMB({
  children,
  variant = "primary",
  isLoading = false,
  loadingText = "Please wait...",
  disabled,
  className = "",
  ...props
}: ButtonPropsMB) {
  const buttonClassName = [
    "ui-button",
    `ui-button-${variant}`,
    className,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <button
      {...props}
      className={buttonClassName}
      disabled={Boolean(disabled || isLoading)}
      aria-busy={isLoading || undefined}
    >
      {isLoading ? loadingText : children}
    </button>
  );
}