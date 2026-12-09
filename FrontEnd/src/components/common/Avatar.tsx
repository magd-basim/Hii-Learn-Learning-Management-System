import { useEffect, useState } from "react";

type AvatarPropsMB = {
  name: string;
  imageUrl?: string | null;
  size?: "small" | "medium" | "large";
};

export default function AvatarMB({
  name,
  imageUrl,
  size = "medium",
}: AvatarPropsMB) {
  const [hasImageError, setHasImageError] =
    useState(false);

  useEffect(() => {
    setHasImageError(false);
  }, [imageUrl]);

  const initials = name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part.charAt(0).toUpperCase())
    .join("");

  const avatarClassName = [
    "user-avatar",
    `avatar-${size}`,
  ].join(" ");

  if (imageUrl && !hasImageError) {
    return (
      <img
        className={avatarClassName}
        src={imageUrl}
        alt={`${name || "User"} profile`}
        loading="lazy"
        decoding="async"
        onError={() => setHasImageError(true)}
      />
    );
  }

  return (
    <span
      className={`${avatarClassName} avatar-fallback`}
      role="img"
      aria-label={`${name || "User"} avatar`}
    >
      {initials || "U"}
    </span>
  );
}