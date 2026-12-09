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

import ButtonMB from "./Button";
import DropdownMB from "./Dropdown";
import ModalMB from "./Modal";
import ConfirmDialogMB from "./ConfirmDialog";
import TabsMB, {
  type TabItemMB,
} from "./Tabs";

describe("Interactive UI Components", () => {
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

  it("renders a loading button as disabled", () => {
    renderMB(
      <ButtonMB isLoading>
        Save
      </ButtonMB>
    );

    const button =
      container.querySelector<HTMLButtonElement>(
        "button"
      );

    expect(button?.disabled).toBe(true);

    expect(button?.textContent).toContain(
      "Please wait..."
    );
  });

  it("opens and closes a dropdown using Escape", () => {
    renderMB(
      <DropdownMB label="Actions">
        <button type="button">
          Edit
        </button>
      </DropdownMB>
    );

    const trigger =
      container.querySelector<HTMLButtonElement>(
        ".dropdown > button"
      );

    trigger?.click();

    expect(
      container.querySelector(".dropdown-content")
    ).not.toBeNull();

    document.dispatchEvent(
      new KeyboardEvent("keydown", {
        key: "Escape",
      })
    );

    expect(
      container.querySelector(".dropdown-content")
    ).toBeNull();
  });

  it("changes tabs using the keyboard", () => {
    const onChangeMB = vi.fn();

    const tabs: TabItemMB[] = [
      {
        id: "overview",
        label: "Overview",
        content: <p>Overview content</p>,
      },
      {
        id: "details",
        label: "Details",
        content: <p>Details content</p>,
      },
    ];

    renderMB(
      <TabsMB
        tabs={tabs}
        activeTab="overview"
        onChange={onChangeMB}
      />
    );

    const firstTab =
      container.querySelector<HTMLButtonElement>(
        '[role="tab"]'
      );

    firstTab?.dispatchEvent(
      new KeyboardEvent("keydown", {
        key: "ArrowRight",
        bubbles: true,
      })
    );

    expect(onChangeMB).toHaveBeenCalledWith(
      "details"
    );
  });

  it("requests modal closure when Escape is pressed", () => {
    const onCloseMB = vi.fn();

    renderMB(
      <ModalMB
        title="Edit course"
        isOpen
        onClose={onCloseMB}
      >
        <button type="button">
          Save
        </button>
      </ModalMB>
    );

    expect(
      container.querySelector('[role="dialog"]')
    ).not.toBeNull();

    document.dispatchEvent(
      new KeyboardEvent("keydown", {
        key: "Escape",
      })
    );

    expect(onCloseMB).toHaveBeenCalled();
  });

  it("renders a confirmation dialog with explicit actions", () => {
    const onConfirmMB = vi.fn();
    const onCancelMB = vi.fn();

    renderMB(
      <ConfirmDialogMB
        title="Delete course"
        message="Are you sure?"
        isOpen
        onConfirm={onConfirmMB}
        onCancel={onCancelMB}
      />
    );

    expect(
      container.querySelector('[role="alertdialog"]')
    ).not.toBeNull();

    const confirmButton = Array.from(
      container.querySelectorAll("button")
    ).find((button) =>
      button.textContent?.includes("Confirm")
    );

    confirmButton?.click();

    expect(onConfirmMB).toHaveBeenCalled();
  });
});