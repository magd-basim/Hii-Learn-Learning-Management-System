
import type {
  ButtonHTMLAttributes,
  ReactNode,
} from "react";

import { LoaderCircle } from "lucide-react";

import { cnMB } from "../../lib/cn";

type ButtonVariantMB =
  | "primary"
  | "secondary"
  | "outline"
  | "ghost"
  | "danger"
  | "link";

type ButtonSizeMB =
  | "small"
  | "medium"
  | "large"
  | "icon";

type ButtonPropsMB =
  ButtonHTMLAttributes<HTMLButtonElement> & {
    children: ReactNode;
    variant?: ButtonVariantMB;
    size?: ButtonSizeMB;
    isLoading?: boolean;
    loadingText?: string;
  };

const buttonVariantsMB: Record<ButtonVariantMB, string> = {
  primary:
    "bg-brand-primary text-white shadow-soft hover:bg-brand-primary-hover active:bg-brand-primary-active",

  secondary:
    "border border-border bg-surface-elevated text-text-primary hover:bg-surface-hover",

  outline:
    "border border-border-strong bg-transparent text-text-primary hover:border-brand-primary hover:bg-brand-primary-soft",

  ghost:
    "bg-transparent text-text-secondary hover:bg-surface-hover hover:text-text-primary",

  danger:
    "bg-danger text-white hover:brightness-110 active:brightness-95",

  link:
    "h-auto bg-transparent p-0 text-brand-secondary underline-offset-4 hover:text-brand-primary-hover hover:underline",
};

const buttonSizesMB: Record<ButtonSizeMB, string> = {
  small: "min-h-8 px-3 text-xs",
  medium: "min-h-10 px-4 text-sm",
  large: "min-h-12 px-6 text-base",
  icon: "size-10 p-0",
};

export default function ButtonMB({
  children,
  variant = "primary",
  size = "medium",
  isLoading = false,
  loadingText = "Please wait...",
  disabled,
  className,
  type,
  ...props
}: ButtonPropsMB) {
  const isDisabledMB = Boolean(disabled || isLoading);

  return (
    <button
      {...props}
      type={type}
      className={cnMB(
        "inline-flex items-center justify-center gap-2 rounded-lg font-semibold",
        "transition-colors duration-200",
        "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-border-focus focus-visible:ring-offset-2 focus-visible:ring-offset-background",
        "disabled:pointer-events-none disabled:opacity-50",
        buttonVariantsMB[variant],
        buttonSizesMB[size],
        className,
      )}
      disabled={isDisabledMB}
      aria-busy={isLoading || undefined}
    >
      {isLoading && (
        <LoaderCircle
          size={17}
          className="shrink-0 animate-spin"
          aria-hidden="true"
        />
      )}

      <span>
        {isLoading ? loadingText : children}
      </span>
    </button>
  );
}
