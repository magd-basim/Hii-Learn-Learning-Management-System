import {
  useId,
  useRef,
  type KeyboardEvent,
  type ReactNode,
} from "react";

export type TabItemMB = {
  id: string;
  label: string;
  content: ReactNode;
};

type TabsPropsMB = {
  tabs: TabItemMB[];
  activeTab: string;
  onChange: (tabId: string) => void;
};

export default function TabsMB({
  tabs,
  activeTab,
  onChange,
}: TabsPropsMB) {
  const tabsId = useId();

  const tabRefsMB = useRef<
    Array<HTMLButtonElement | null>
  >([]);

  const selectedTab = tabs.find(
    (tab) => tab.id === activeTab
  );

  function handleTabKeyboardMB(
    event: KeyboardEvent<HTMLButtonElement>,
    currentIndex: number
  ) {
    if (tabs.length === 0) {
      return;
    }

    const isRTL =
      event.currentTarget.closest("[dir]")?.getAttribute(
        "dir"
      ) === "rtl";

    let nextIndex = currentIndex;

    if (event.key === "ArrowRight") {
      event.preventDefault();

      nextIndex = isRTL
        ? currentIndex - 1
        : currentIndex + 1;
    } else if (event.key === "ArrowLeft") {
      event.preventDefault();

      nextIndex = isRTL
        ? currentIndex + 1
        : currentIndex - 1;
    } else if (event.key === "Home") {
      event.preventDefault();
      nextIndex = 0;
    } else if (event.key === "End") {
      event.preventDefault();
      nextIndex = tabs.length - 1;
    } else {
      return;
    }

    if (nextIndex < 0) {
      nextIndex = tabs.length - 1;
    }

    if (nextIndex >= tabs.length) {
      nextIndex = 0;
    }

    const nextTab = tabs[nextIndex];

    onChange(nextTab.id);

    tabRefsMB.current[nextIndex]?.focus();
  }

  return (
    <section className="tabs">
      <div
        className="tabs-list"
        role="tablist"
        aria-label="Content sections"
      >
        {tabs.map((tab, index) => {
          const isActive = activeTab === tab.id;

          const tabElementId =
            `${tabsId}-tab-${index}`;

          return (
            <button
              key={tab.id}
              ref={(element) => {
                tabRefsMB.current[index] = element;
              }}
              id={tabElementId}
              type="button"
              role="tab"
              aria-selected={isActive}
              aria-controls={`${tabsId}-panel`}
              tabIndex={isActive ? 0 : -1}
              onClick={() => onChange(tab.id)}
              onKeyDown={(event) => {
                handleTabKeyboardMB(event, index);
              }}
            >
              {tab.label}
            </button>
          );
        })}
      </div>

      <div
        id={`${tabsId}-panel`}
        className="tabs-content"
        role="tabpanel"
        aria-labelledby={
          selectedTab
            ? `${tabsId}-tab-${tabs.indexOf(selectedTab)}`
            : undefined
        }
        tabIndex={0}
      >
        {selectedTab?.content}
      </div>
    </section>
  );
}