
import { useEffect, useState } from "react";

import { cnMB } from "../../lib/cn";

type AvatarSizeMB =
  | "small"
  | "medium"
  | "large";

type AvatarPropsMB = {
  name: string;
  imageUrl?: string | null;
  size?: AvatarSizeMB;
  className?: string;
};

const avatarSizesMB: Record<AvatarSizeMB, string> = {
  small: "size-8 text-xs",
  medium: "size-10 text-sm",
  large: "size-14 text-base",
};

export default function AvatarMB({
  name,
  imageUrl,
  size = "medium",
  className,
}: AvatarPropsMB) {
  const [hasImageErrorMB, setHasImageErrorMB] = useState(false);

  useEffect(() => {
    setHasImageErrorMB(false);
  }, [imageUrl]);

  const initialsMB = name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((partMB) => partMB.charAt(0).toUpperCase())
    .join("");

  const avatarClassNameMB = cnMB(
    "inline-flex shrink-0 items-center justify-center overflow-hidden rounded-full",
    "border border-border bg-brand-primary-soft font-semibold text-brand-secondary",
    avatarSizesMB[size],
    className,
  );

  if (imageUrl && !hasImageErrorMB) {
    return (
      <img
        className={avatarClassNameMB}
        src={imageUrl}
        alt={`${name || "User"} profile`}
        loading="lazy"
        decoding="async"
        onError={() => setHasImageErrorMB(true)}
      />
    );
  }

  return (
    <span
      className={cnMB(
        avatarClassNameMB,
        "avatar-fallback",
      )}
      role="img"
      aria-label={`${name || "User"} avatar`}
    >
      {initialsMB || "U"}
    </span>
  );
}
