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

import AvatarMB from "./Avatar";
import CardMB from "./Card";
import PaginationMB from "./Pagination";
import StatusBadgeMB from "./StatusBadge";
import TableMB, {
  type TableColumnMB,
} from "./Table";

import EmptyStateMB from "../feedback/EmptyState";
import SkeletonMB from "../feedback/Skeleton";

type TestRowMB = {
  id: number;
  name: string;
};

describe("Shared UI Components", () => {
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

  it("renders a status badge with a semantic tone", () => {
    renderMB(
      <StatusBadgeMB status="PENDING" />
    );

    const badge =
      container.querySelector(".status-badge");

    expect(badge).not.toBeNull();

    expect(badge?.textContent).toBe("pending");

    expect(
      badge?.classList.contains("status-tone-warning")
    ).toBe(true);
  });

  it("renders unknown statuses without assigning a false state", () => {
    renderMB(
      <StatusBadgeMB status="CUSTOM_STATE" />
    );

    const badge =
      container.querySelector(".status-badge");

    expect(badge?.textContent).toBe("custom state");

    expect(
      badge?.classList.contains("status-tone-neutral")
    ).toBe(true);
  });

  it("renders a card with its selected variant", () => {
    renderMB(
      <CardMB
        title="Course statistics"
        variant="elevated"
      >
        <p>Course content</p>
      </CardMB>
    );

    expect(
      container.querySelector(".ui-card-elevated")
    ).not.toBeNull();

    expect(container.textContent).toContain(
      "Course statistics"
    );

    expect(container.textContent).toContain(
      "Course content"
    );
  });

  it("renders table rows using the supplied columns", () => {
    const columns: TableColumnMB<TestRowMB>[] = [
      {
        key: "name",
        title: "Name",
        render: (item) => item.name,
      },
    ];

    renderMB(
      <TableMB
        columns={columns}
        data={[
          {
            id: 1,
            name: "Test Student",
          },
        ]}
        getRowKey={(item) => item.id}
      />
    );

    expect(
      container.querySelector(".data-table")
    ).not.toBeNull();

    expect(container.textContent).toContain(
      "Test Student"
    );
  });

  it("renders an empty table message", () => {
    renderMB(
      <TableMB<TestRowMB>
        columns={[]}
        data={[]}
        getRowKey={(item) => item.id}
        emptyMessage="No students found."
      />
    );

    expect(container.textContent).toContain(
      "No students found."
    );
  });

  it("renders the table loading state", () => {
    renderMB(
      <TableMB<TestRowMB>
        columns={[]}
        data={[]}
        getRowKey={(item) => item.id}
        isLoading
        loadingMessage="Loading students..."
      />
    );

    expect(container.textContent).toContain(
      "Loading students..."
    );
  });

  it("calls the pagination callback with the next page", () => {
    const onPageChangeMB = vi.fn();

    renderMB(
      <PaginationMB
        page={2}
        totalPages={4}
        onPageChange={onPageChangeMB}
      />
    );

    const nextButton =
      container.querySelector<HTMLButtonElement>(
        '[aria-label="Next page"]'
      );

    expect(nextButton).not.toBeNull();

    nextButton?.click();

    expect(onPageChangeMB).toHaveBeenCalledWith(3);
  });

  it("uses the avatar fallback when an image fails", () => {
    renderMB(
      <AvatarMB
        name="Ahmed Mohammed"
        imageUrl="/invalid-avatar.png"
      />
    );

    const image =
      container.querySelector<HTMLImageElement>("img");

    expect(image).not.toBeNull();

    image?.dispatchEvent(new Event("error"));

    expect(
      container.querySelector(".avatar-fallback")
    ).not.toBeNull();

    expect(container.textContent).toContain("AM");
  });

  it("renders the empty state with its title", () => {
    renderMB(
      <EmptyStateMB
        title="No courses"
        description="There are no courses available."
      />
    );

    expect(container.textContent).toContain(
      "No courses"
    );

    expect(container.textContent).toContain(
      "There are no courses available."
    );
  });

  it("renders the skeleton as decorative content", () => {
    renderMB(
      <SkeletonMB
        variant="text"
        count={3}
      />
    );

    expect(
      container.querySelectorAll(".skeleton")
    ).toHaveLength(3);

    expect(
      container.querySelector("[aria-hidden='true']")
    ).not.toBeNull();
  });
});