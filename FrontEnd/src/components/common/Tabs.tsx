import type { ReactNode } from "react";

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
  const selectedTab = tabs.find(
    (tab) => tab.id === activeTab,
  );

  return (
    <section className="tabs">
      <div className="tabs-list" role="tablist">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            type="button"
            role="tab"
            aria-selected={activeTab === tab.id}
            onClick={() => onChange(tab.id)}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <div className="tabs-content" role="tabpanel">
        {selectedTab?.content}
      </div>
    </section>
  );
}
