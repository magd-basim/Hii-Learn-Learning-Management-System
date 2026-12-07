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
  const initials = name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part.charAt(0).toUpperCase())
    .join("");

  if (imageUrl) {
    return (
      <img
        className={`user-avatar avatar-${size}`}
        src={imageUrl}
        alt={`${name} profile`}
      />
    );
  }

  return (
    <span
      className={`user-avatar avatar-fallback avatar-${size}`}
      aria-label={name}
    >
      {initials || "U"}
    </span>
  );
}
