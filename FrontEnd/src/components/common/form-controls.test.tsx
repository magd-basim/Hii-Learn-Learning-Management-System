import type { ReactNode } from "react";

import { flushSync } from "react-dom";
import {
  createRoot,
  type Root,
} from "react-dom/client";

import {
  afterEach,
  beforeEach,
  describe,
  expect,
  it,
  vi,
} from "vitest";

import CheckboxFieldMB from "./CheckboxField";
import RadioGroupFieldMB from "./RadioGroupField";
import SwitchFieldMB from "./SwitchField";

describe("Form Controls", () => {
  let container: HTMLDivElement;
  let root: Root;

  beforeEach(() => {
    container = document.createElement("div");

    document.body.appendChild(container);

    root = createRoot(container);
  });

  afterEach(() => {
    flushSync(() => {
      root.unmount();
    });

    container.remove();
  });

  function renderMB(element: ReactNode) {
    flushSync(() => {
      root.render(element);
    });
  }

  it("renders an accessible checkbox", () => {
    renderMB(
      <CheckboxFieldMB
        label="Accept terms"
        name="accept_terms"
      />
    );

    const checkbox =
      container.querySelector<HTMLInputElement>(
        'input[type="checkbox"]'
      );

    expect(checkbox).not.toBeNull();

    expect(
      container.querySelector("label")?.textContent
    ).toContain("Accept terms");
  });

  it("renders radio options", () => {
    renderMB(
      <RadioGroupFieldMB
        label="Account type"
        name="account_type"
        options={[
          {
            label: "Student",
            value: "student",
          },
          {
            label: "Instructor",
            value: "instructor",
          },
        ]}
        value="student"
        onChange={() => undefined}
      />
    );

    const radioInputs =
      container.querySelectorAll(
        'input[type="radio"]'
      );

    expect(radioInputs).toHaveLength(2);

    expect(
      (radioInputs[0] as HTMLInputElement).checked
    ).toBe(true);
  });

  it("calls the radio change callback", () => {
    const onChangeMB = vi.fn();

    renderMB(
      <RadioGroupFieldMB
        label="Account type"
        name="account_type"
        options={[
          {
            label: "Student",
            value: "student",
          },
          {
            label: "Instructor",
            value: "instructor",
          },
        ]}
        value="student"
        onChange={onChangeMB}
      />
    );

    const instructorRadio =
      container.querySelector<HTMLInputElement>(
        'input[value="instructor"]'
      );

    instructorRadio?.click();

    expect(onChangeMB).toHaveBeenCalledWith(
      "instructor"
    );
  });

  it("calls the switch callback with the new state", () => {
    const onChangeMB = vi.fn();

    renderMB(
      <SwitchFieldMB
        label="Enable notifications"
        checked={false}
        onChange={onChangeMB}
      />
    );

    const switchInput =
      container.querySelector<HTMLInputElement>(
        '[role="switch"]'
      );

    expect(switchInput).not.toBeNull();

    switchInput?.click();

    expect(onChangeMB).toHaveBeenCalledWith(true);
  });

  it("disables the switch when requested", () => {
    renderMB(
      <SwitchFieldMB
        label="Enable notifications"
        checked={false}
        disabled
        onChange={() => undefined}
      />
    );

    const switchInput =
      container.querySelector<HTMLInputElement>(
        '[role="switch"]'
      );

    expect(switchInput?.disabled).toBe(true);
  });
});