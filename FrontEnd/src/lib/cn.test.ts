import { describe, expect, it } from "vitest";
import { cnMB } from "./cn";

describe("cnMB", () => {
  it("merges multiple class strings", () => {
    expect(cnMB("px-4", "py-2", "rounded-lg")).toBe("px-4 py-2 rounded-lg");
  });

  it("ignores falsy values", () => {
    expect(cnMB("base", false, null, undefined, "", "active")).toBe("base active");
  });

  it("resolves conflicting Tailwind utility classes", () => {
    expect(cnMB("px-2 py-1 text-sm", "px-4 text-lg")).toBe("py-1 px-4 text-lg");
  });

  it("handles conditional objects and arrays", () => {
    expect(cnMB(["flex", { "opacity-50": true, hidden: false }])).toBe("flex opacity-50");
  });
});