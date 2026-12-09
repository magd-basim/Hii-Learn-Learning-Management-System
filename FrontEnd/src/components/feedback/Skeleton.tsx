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

  const skeletonStyle: CSSProperties = {
    width: getDimensionMB(width),
    height: getDimensionMB(height),
  };

  const skeletonClassName = [
    "skeleton",
    `skeleton-${variant}`,
    className,
  ]
    .filter(Boolean)
    .join(" ");

  if (variant === "text" && safeCount > 1) {
    return (
      <div
        className="skeleton-lines"
        aria-hidden="true"
      >
        {Array.from(
          { length: safeCount },
          (_, index) => (
            <span
              key={index}
              className={skeletonClassName}
              style={{
                ...skeletonStyle,
                width:
                  index === safeCount - 1
                    ? "72%"
                    : skeletonStyle.width ?? "100%",
              }}
            />
          )
        )}
      </div>
    );
  }

  return (
    <span
      className={skeletonClassName}
      style={skeletonStyle}
      aria-hidden="true"
    />
  );
}