
import { describe, expect, it } from "vitest";

import {
  getErrorMessageMB,
  formatDateMB,
  formatFullNameMB,
} from "./utilities";

describe("Frontend Utilities", () => {

  it("should return API error message", () => {

    const result = getErrorMessageMB({
      message: "Invalid credentials",
      statusCode: 401,
    });

    expect(result).toBe("Invalid credentials");
  });

  it("should return default error message", () => {

    const result = getErrorMessageMB(null);

    expect(result).toBe(
      "An unexpected error occurred"
    );
  });

  it("should format full name", () => {

    const result = formatFullNameMB(
      "Ahmed",
      "Mohammed"
    );

    expect(result).toBe("Ahmed Mohammed");
  });

  it("should handle invalid date", () => {

    const result = formatDateMB("invalid-date");

    expect(result).toBe("Invalid date");
  });
});
