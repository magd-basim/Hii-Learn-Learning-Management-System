
import {
  useEffect,
  useId,
  useState,
} from "react";

import {
  Link,
  Outlet,
  useLocation,
} from "react-router-dom";

import IconMB from "../common/Icon";

export default function PublicLayoutMB() {
  const navigationId = useId();
  const location = useLocation();

  const [isNavigationOpen, setIsNavigationOpen] =
    useState(false);

  useEffect(() => {
    setIsNavigationOpen(false);
  }, [location.pathname]);

  function closeNavigationMB() {
    setIsNavigationOpen(false);
  }

  return (
    <div className="min-h-screen bg-background text-text-primary">
      <a
        href="#main-content"
        className="fixed left-4 top-3 z-[100] -translate-y-20 rounded-lg bg-brand-primary px-4 py-2 font-semibold text-white shadow-elevated transition-transform focus:translate-y-0"
      >
        Skip to content
      </a>

      <header className="sticky top-0 z-40 border-b border-border-subtle bg-background/90 backdrop-blur-xl">
        <div className="mx-auto flex min-h-[76px] w-full max-w-[1440px] items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
          <Link
            to="/"
            className="group inline-flex shrink-0 items-center gap-3"
            onClick={closeNavigationMB}
            aria-label="Hii Learn home"
          >
            <span className="grid size-10 place-items-center rounded-xl bg-brand-primary text-lg font-extrabold text-white shadow-glow transition-transform group-hover:scale-105">
              H
            </span>

            <span className="text-xl font-extrabold tracking-tight text-text-primary">
              Hii <span className="text-brand-secondary">Learn</span>
            </span>
          </Link>

          <button
            type="button"
            className="inline-flex size-10 items-center justify-center rounded-lg border border-border bg-surface text-text-secondary transition-colors hover:border-brand-primary hover:bg-surface-hover hover:text-text-primary md:hidden"
            aria-label={
              isNavigationOpen
                ? "Close navigation"
                : "Open navigation"
            }
            aria-controls={navigationId}
            aria-expanded={isNavigationOpen}
            onClick={() => {
              setIsNavigationOpen((current) => !current);
            }}
          >
            <IconMB
              name={isNavigationOpen ? "close" : "menu"}
              size={20}
            />
          </button>

          <nav
            id={navigationId}
            aria-label="Main navigation"
            className={[
              "absolute inset-x-0 top-full border-b border-border bg-background px-4 py-4 shadow-elevated",
              "md:static md:flex md:items-center md:gap-2 md:border-0 md:bg-transparent md:p-0 md:shadow-none",
              isNavigationOpen ? "flex flex-col gap-2" : "hidden md:flex",
            ].join(" ")}
          >
            <Link
              to="/courses"
              onClick={closeNavigationMB}
              className="rounded-lg px-4 py-2.5 text-sm font-medium text-text-secondary transition-colors hover:bg-surface-hover hover:text-text-primary"
            >
              Courses
            </Link>

            <Link
              to="/login"
              onClick={closeNavigationMB}
              className="rounded-lg px-4 py-2.5 text-sm font-semibold text-text-secondary transition-colors hover:bg-surface-hover hover:text-text-primary"
            >
              Login
            </Link>

            <Link
              to="/register"
              onClick={closeNavigationMB}
              className="inline-flex min-h-10 items-center justify-center rounded-lg bg-brand-primary px-5 py-2.5 text-sm font-semibold text-white shadow-soft transition-colors hover:bg-brand-primary-hover"
            >
              Get started
            </Link>
          </nav>
        </div>
      </header>

      <main
        id="main-content"
        className="mx-auto min-h-[calc(100vh-76px)] w-full max-w-[1440px] px-4 py-8 sm:px-6 lg:px-8 lg:py-10"
        tabIndex={-1}
      >
        <Outlet />
      </main>

      <footer className="border-t border-border-subtle bg-background-soft">
        <div className="mx-auto flex w-full max-w-[1440px] flex-col gap-3 px-4 py-6 text-sm text-text-muted sm:flex-row sm:items-center sm:justify-between sm:px-6 lg:px-8">
          <p>
            © {new Date().getFullYear()} Hii Learn.
            All rights reserved.
          </p>

          <p>
            Learn. Grow. Achieve.
          </p>
        </div>
      </footer>
    </div>
  );
}
