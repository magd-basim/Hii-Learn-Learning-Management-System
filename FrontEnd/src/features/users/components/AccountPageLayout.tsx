import type { ReactNode } from "react";
import { NavLink } from "react-router-dom";

import PageContainerMB from "../../../components/common/PageContainer";

type AccountPageLayoutPropsMB = {
  children: ReactNode;
};

const accountLinksMB = [
  {
    label: "Overview",
    to: "/profile",
    end: true,
  },
  {
    label: "Edit profile",
    to: "/profile/edit",
    end: true,
  },
  {
    label: "Change password",
    to: "/profile/change-password",
    end: true,
  },
  {
    label: "Security",
    to: "/profile/security",
    end: true,
  },
  {
    label: "Active sessions",
    to: "/profile/sessions",
    end: true,
  },
] as const;

export default function AccountPageLayoutMB({
  children,
}: AccountPageLayoutPropsMB) {
  return (
    <PageContainerMB className="max-w-5xl">
      <div className="space-y-6">
        <div>
          <p className="mb-2 text-xs font-bold uppercase tracking-[0.16em] text-brand-secondary">
            Account
          </p>

          <nav
            aria-label="Account settings"
            className="flex flex-wrap gap-2 rounded-2xl border border-border-subtle bg-surface p-2"
          >
            {accountLinksMB.map((linkMB) => (
              <NavLink
                key={linkMB.to}
                to={linkMB.to}
                end={linkMB.end}
                className={({ isActive }) =>
                  [
                    "inline-flex min-h-10 items-center justify-center rounded-lg px-4 py-2 text-sm font-semibold",
                    "transition-colors duration-200 motion-reduce:transition-none",
                    "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-primary focus-visible:ring-offset-2 focus-visible:ring-offset-background",
                    isActive
                      ? "border border-brand-primary/30 bg-brand-primary-soft text-brand-secondary"
                      : "border border-transparent text-text-secondary hover:bg-surface-hover hover:text-text-primary",
                  ].join(" ")
                }
              >
                {linkMB.label}
              </NavLink>
            ))}
          </nav>
        </div>

        <div className="min-w-0 space-y-6">
          {children}
        </div>
      </div>
    </PageContainerMB>
  );
}