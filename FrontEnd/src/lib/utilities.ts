
import type { ApiErrorMB } from "../types/api";

export function getErrorMessageMB(
  error: unknown
): string {

  if (
    error &&
    typeof error === "object" &&
    "message" in error
  ) {

    const apiError = error as ApiErrorMB;

    return apiError.message;
  }

  return "An unexpected error occurred";
}

export function formatDateMB(
  dateValue: string | Date
): string {

  const date = new Date(dateValue);

  if (Number.isNaN(date.getTime())) {
    return "Invalid date";
  }

  return new Intl.DateTimeFormat(
    "en",
    {
      year: "numeric",
      month: "short",
      day: "numeric",
    }
  ).format(date);
}

export function formatFullNameMB(
  firstName: string,
  lastName: string
): string {

  return `${firstName.trim()} ${lastName.trim()}`.trim();
}
