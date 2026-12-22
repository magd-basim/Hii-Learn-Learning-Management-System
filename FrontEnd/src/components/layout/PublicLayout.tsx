
import {
  useEffect,
  useId,
  useState,
  type FormEvent,
} from "react";

import {
  Link,
  NavLink,
  Outlet,
  useLocation,
  useNavigate,
} from "react-router-dom";

import IconMB from "../common/Icon";
import { useAuthMB } from "../../features/auth/context/AuthContext";

type NavigationLinkPropsMB = {
  isActive: boolean;
  isPrimary?: boolean;
};

function getNavigationLinkClassNameMB({
  isActive,
  isPrimary = false,
}: NavigationLinkPropsMB): string {
  const baseClassName =
    "inline-flex min-h-10 items-center justify-center rounded-lg px-4 py-2.5 text-sm font-semibold transition-colors";

  if (isPrimary) {
    return [
      baseClassName,
      "bg-brand-primary text-white shadow-soft",
      "hover:bg-brand-primary-hover",
    ].join(" ");
  }

  return [
    baseClassName,
    isActive
      ? "bg-surface-hover text-text-primary"
      : "text-text-secondary hover:bg-surface-hover hover:text-text-primary",
  ].join(" ");
}

export default function PublicLayoutMB() {
  const navigationId = useId();

  const location = useLocation();
  const navigate = useNavigate();

  const { isAuthenticated } = useAuthMB();

  const [isNavigationOpen, setIsNavigationOpen] =
    useState(false);

  const [isCertificateFormOpen, setIsCertificateFormOpen] =
    useState(false);

  const [certificateCode, setCertificateCode] =
    useState("");

  useEffect(() => {
    setIsNavigationOpen(false);
    setIsCertificateFormOpen(false);
  }, [location.pathname]);

  function closeNavigationMB() {
    setIsNavigationOpen(false);
    setIsCertificateFormOpen(false);
  }

  function handleCertificateVerificationMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    const normalizedCode = certificateCode.trim();

    if (!normalizedCode) {
      return;
    }

    closeNavigationMB();

    navigate(
      `/certificates/verify/${encodeURIComponent(normalizedCode)}`,
    );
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
        <div className="relative mx-auto flex min-h-[76px] w-full max-w-[1440px] items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">

          {/* Brand */}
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
              Hii{" "}
              <span className="text-brand-secondary">
                Learn
              </span>
            </span>
          </Link>

          {/* Mobile navigation toggle */}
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

          {/* Main navigation */}
          <nav
            id={navigationId}
            aria-label="Main navigation"
            className={[
              "absolute inset-x-0 top-full border-b border-border bg-background px-4 py-4 shadow-elevated",
              "md:static md:flex md:items-center md:gap-2 md:border-0 md:bg-transparent md:p-0 md:shadow-none",
              isNavigationOpen
                ? "flex flex-col gap-2"
                : "hidden md:flex",
            ].join(" ")}
          >
            <NavLink
              to="/"
              end
              onClick={closeNavigationMB}
              className={({ isActive }) =>
                getNavigationLinkClassNameMB({
                  isActive,
                })
              }
            >
              Home
            </NavLink>

            <NavLink
              to="/courses"
              onClick={closeNavigationMB}
              className={({ isActive }) =>
                getNavigationLinkClassNameMB({
                  isActive,
                })
              }
            >
              Courses
            </NavLink>

            {/* Certificate verification */}
            <div className="relative">
              <button
                type="button"
                aria-expanded={isCertificateFormOpen}
                aria-controls={`${navigationId}-certificate-form`}
                onClick={() => {
                  setIsCertificateFormOpen(
                    (current) => !current,
                  );
                }}
                className={[
                  "inline-flex min-h-10 w-full items-center justify-center rounded-lg px-4 py-2.5 text-sm font-semibold transition-colors md:w-auto",
                  isCertificateFormOpen
                    ? "bg-surface-hover text-text-primary"
                    : "text-text-secondary hover:bg-surface-hover hover:text-text-primary",
                ].join(" ")}
              >
                Verify certificate
              </button>

              {isCertificateFormOpen && (
                <form
                  id={`${navigationId}-certificate-form`}
                  onSubmit={handleCertificateVerificationMB}
                  className="mt-2 grid w-full gap-3 rounded-xl border border-border bg-surface p-4 shadow-elevated md:absolute md:right-0 md:top-[calc(100%+0.5rem)] md:z-50 md:mt-0 md:w-[340px]"
                >
                  <div>
                    <label
                      htmlFor={`${navigationId}-certificate-code`}
                      className="mb-1 block text-sm font-semibold text-text-primary"
                    >
                      Certificate verification code
                    </label>

                    <p className="text-xs text-text-muted">
                      Enter the verification code printed on your certificate.
                    </p>
                  </div>

                  <input
                    id={`${navigationId}-certificate-code`}
                    type="text"
                    value={certificateCode}
                    onChange={(event) => {
                      setCertificateCode(event.target.value);
                    }}
                    placeholder="Enter verification code"
                    autoComplete="off"
                    required
                    className="min-h-11 w-full rounded-lg border border-border bg-background px-3 text-sm text-text-primary outline-none transition-colors placeholder:text-text-muted focus:border-brand-primary"
                  />

                  <button
                    type="submit"
                    disabled={!certificateCode.trim()}
                    className="inline-flex min-h-10 items-center justify-center rounded-lg bg-brand-primary px-4 py-2 text-sm font-semibold text-white transition-colors hover:bg-brand-primary-hover disabled:cursor-not-allowed disabled:opacity-50"
                  >
                    Verify certificate
                  </button>
                </form>
              )}
            </div>

            {/* Authentication navigation */}
            {isAuthenticated ? (
              <NavLink
                to="/profile"
                onClick={closeNavigationMB}
                className={({ isActive }) =>
                  getNavigationLinkClassNameMB({
                    isActive,
                    isPrimary: true,
                  })
                }
              >
                My account
              </NavLink>
            ) : (
              <>
                <NavLink
                  to="/login"
                  onClick={closeNavigationMB}
                  className={({ isActive }) =>
                    getNavigationLinkClassNameMB({
                      isActive,
                    })
                  }
                >
                  Login
                </NavLink>

                <NavLink
                  to="/register"
                  onClick={closeNavigationMB}
                  className={({ isActive }) =>
                    getNavigationLinkClassNameMB({
                      isActive,
                      isPrimary: true,
                    })
                  }
                >
                  Get started
                </NavLink>
              </>
            )}
          </nav>
        </div>
      </header>

      {/* Page content */}
      <main
        id="main-content"
        className="mx-auto min-h-[calc(100vh-76px)] w-full max-w-[1440px] px-4 py-8 sm:px-6 lg:px-8 lg:py-10"
        tabIndex={-1}
      >
        <Outlet />
      </main>

      {/* Footer */}
      <footer className="border-t border-border-subtle bg-background-soft">
        <div className="mx-auto flex w-full max-w-[1440px] flex-col gap-4 px-4 py-7 text-sm text-text-muted sm:flex-row sm:items-center sm:justify-between sm:px-6 lg:px-8">

          <div className="flex flex-col gap-1">
            <Link
              to="/"
              className="w-fit font-bold text-text-primary transition-colors hover:text-brand-secondary"
            >
              Hii Learn
            </Link>

            <p>
              © {new Date().getFullYear()} Hii Learn.
              All rights reserved.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-x-5 gap-y-2">
            <Link
              to="/courses"
              className="transition-colors hover:text-text-primary"
            >
              Explore courses
            </Link>

            <Link
              to="/login"
              className="transition-colors hover:text-text-primary"
            >
              Sign in
            </Link>

            <span className="text-text-secondary">
              Learn. Grow. Achieve.
            </span>
          </div>
        </div>
      </footer>
    </div>
  );
}
