
import type { CSSProperties } from "react";

type SkeletonVariantMB =
  | "text"
  | "rectangle"
  | "circle";

type SkeletonPropsMB = {
  variant?: SkeletonVariantMB;
  width?: string | number;
  height?: string | number;
  count?: number;
  className?: string;
};

function getDimensionMB(
  value: string | number | undefined
): string | undefined {
  if (typeof value === "number") {
    return `${value}px`;
  }

  return value;
}

export default function SkeletonMB({
  variant = "text",
  width,
  height,
  count = 1,
  className = "",
}: SkeletonPropsMB) {
  const safeCount = Math.max(
    1,
    Math.min(Math.floor(count), 20)
  );

  const skeletonStyleMB: CSSProperties = {
    width: getDimensionMB(width),
    height: getDimensionMB(height),
  };

  const variantClassesMB: Record<SkeletonVariantMB, string> = {
    text: "h-3 rounded-full",
    rectangle: "rounded-xl",
    circle: "rounded-full",
  };

  const skeletonClassMB = [
    "block animate-pulse bg-gradient-to-r from-surface-elevated via-surface-hover to-surface-elevated",
    variantClassesMB[variant],
    className,
  ]
    .filter(Boolean)
    .join(" ");

  if (variant === "text" && safeCount > 1) {
    return (
      <div
        className="grid gap-3"
        aria-hidden="true"
      >
        {Array.from(
          { length: safeCount },
          (_, index) => (
            <span
              key={index}
              className={skeletonClassMB}
              style={{
                ...skeletonStyleMB,
                width:
                  index === safeCount - 1
                    ? "72%"
                    : skeletonStyleMB.width ?? "100%",
              }}
            />
          )
        )}
      </div>
    );
  }

  return (
    <span
      className={skeletonClassMB}
      style={skeletonStyleMB}
      aria-hidden="true"
    />
  );
}
