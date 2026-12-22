import {
  useEffect,
  useId,
  useState,
} from "react";

import {
  NavLink,
  Outlet,
  useLocation,
  useNavigate,
} from "react-router-dom";

import IconMB from "../common/Icon";
import ButtonMB from "../common/Button";

import {
  useAuthMB,
} from "../../features/auth/context/AuthContext";


type DashboardLayoutPropsMB = {
  title: string;
  links: Array<{
    label: string;
    path: string;
    permission?: string;
  }>;
};


export default function DashboardLayoutMB({
  title,
  links,
}: DashboardLayoutPropsMB) {
  const {
    user,
    permissions,
    logoutMB,
  } = useAuthMB();

  const navigate = useNavigate();
  const location = useLocation();

  const sidebarId = useId();

  const [isSidebarOpen, setIsSidebarOpen] =
    useState(false);

  const [isLoggingOut, setIsLoggingOut] =
    useState(false);


  const permissionCodes = permissions.map(
    (item) => item.code,
  );


  const visibleLinksMB = links.filter(
    (link) =>
      !link.permission ||
      permissionCodes.includes(link.permission),
  );


  useEffect(() => {
    setIsSidebarOpen(false);
  }, [location.pathname]);


  useEffect(() => {
    if (!isSidebarOpen) {
      return;
    }

    const previousOverflow =
      document.body.style.overflow;

    document.body.style.overflow = "hidden";


    function handleEscapeMB(
      event: KeyboardEvent,
    ) {
      if (event.key === "Escape") {
        setIsSidebarOpen(false);
      }
    }


    function handleDesktopResizeMB() {
      if (
        window.matchMedia("(min-width: 1024px)").matches
      ) {
        setIsSidebarOpen(false);
      }
    }


    document.addEventListener(
      "keydown",
      handleEscapeMB,
    );

    window.addEventListener(
      "resize",
      handleDesktopResizeMB,
    );


    return () => {
      document.body.style.overflow =
        previousOverflow;

      document.removeEventListener(
        "keydown",
        handleEscapeMB,
      );

      window.removeEventListener(
        "resize",
        handleDesktopResizeMB,
      );
    };
  }, [isSidebarOpen]);


  function closeSidebarMB() {
    setIsSidebarOpen(false);
  }


  async function handleLogoutMB() {
    if (isLoggingOut) {
      return;
    }

    setIsLoggingOut(true);

    try {
      await logoutMB();

      navigate("/login", {
        replace: true,
      });
    } finally {
      setIsLoggingOut(false);
    }
  }


  const userNameMB = [
    user?.first_name,
    user?.last_name,
  ]
    .filter(Boolean)
    .join(" ") || "Account";


  return (
    <div className="flex min-h-screen min-w-0 bg-background text-text-primary">
      <a
        href="#main-content"
        className="
          fixed left-4 top-3 z-[200]
          -translate-y-20 rounded-lg
          bg-brand-primary px-4 py-2
          font-semibold text-white
          shadow-elevated transition-transform
          focus:translate-y-0
        "
      >
        Skip to content
      </a>


      {/* Mobile and tablet backdrop */}

      {isSidebarOpen && (
        <button
          type="button"
          className="
            fixed inset-0 z-[90]
            bg-black/70 backdrop-blur-[2px]
            lg:hidden
          "
          aria-label="Close navigation"
          onClick={closeSidebarMB}
        />
      )}


      {/* Sidebar */}

      <aside
        id={sidebarId}
        aria-label={`${title} navigation`}
        className={[
          `
            fixed inset-y-0 left-0 z-[100]
            flex w-[270px] max-w-[calc(100vw-32px)]
            flex-col overflow-y-auto
            border-r border-border
            bg-background-soft p-5
            shadow-elevated
            transition-transform duration-200
          `,

          `
            lg:sticky lg:top-0 lg:z-30
            lg:h-screen lg:translate-x-0
            lg:rtl:translate-x-0 lg:shadow-none
          `,

          isSidebarOpen
            ? "translate-x-0"
            : "-translate-x-full",

          "rtl:left-auto rtl:right-0 rtl:border-l rtl:border-r-0",

          isSidebarOpen
            ? "rtl:translate-x-0"
            : "rtl:translate-x-full",
        ].join(" ")}
      >
        <div className="flex min-h-12 items-center justify-between gap-3">
          <NavLink
            to="/"
            className="inline-flex min-w-0 items-center gap-3"
            onClick={closeSidebarMB}
          >
            <span className="
              grid size-9 shrink-0 place-items-center
              rounded-xl bg-brand-primary
              font-extrabold text-white shadow-glow
            ">
              H
            </span>

            <span className="truncate text-lg font-extrabold tracking-tight">
              Hii{" "}
              <span className="text-brand-secondary">
                Learn
              </span>
            </span>
          </NavLink>


          <button
            type="button"
            className="
              grid size-9 shrink-0 place-items-center
              rounded-lg text-text-muted
              transition-colors hover:bg-surface-hover
              hover:text-text-primary lg:hidden
            "
            onClick={closeSidebarMB}
            aria-label="Close navigation"
          >
            <IconMB name="close" size={19} />
          </button>
        </div>


        <div className="mb-5 mt-8">
          <p className="mb-2 text-[11px] font-bold uppercase tracking-[0.16em] text-text-muted">
            Workspace
          </p>

          <h2 className="text-lg font-bold text-text-primary">
            {title}
          </h2>
        </div>


        <nav
          aria-label={`${title} menu`}
          className="flex min-w-0 flex-1 flex-col gap-1.5"
        >
          {visibleLinksMB.map((link) => (
            <NavLink
              key={link.path}
              to={link.path}
              end={
                link.path === "/admin" ||
                link.path === "/instructor" ||
                link.path === "/student"
              }
              onClick={closeSidebarMB}
              className={({ isActive }) =>
                [
                  `
                    flex min-h-11 min-w-0 items-center
                    rounded-lg border px-3.5 py-2.5
                    text-sm font-medium transition-colors
                  `,

                  isActive
                    ? `
                      border-brand-primary/25
                      bg-brand-primary-soft
                      text-white
                      shadow-[inset_3px_0_0_var(--color-brand-primary)]
                    `
                    : `
                      border-transparent
                      text-text-secondary
                      hover:border-border
                      hover:bg-surface-hover
                      hover:text-text-primary
                    `,
                ].join(" ")
              }
            >
              <span className="truncate">
                {link.label}
              </span>
            </NavLink>
          ))}
        </nav>


        <div className="mt-6 border-t border-border-subtle pt-4">
          <div className="mb-3 min-w-0">
            <p className="truncate text-sm font-semibold text-text-primary">
              {userNameMB}
            </p>

            <p className="mt-1 text-xs text-text-muted">
              Signed in
            </p>
          </div>

          <ButtonMB
            type="button"
            variant="secondary"
            className="w-full justify-center"
            isLoading={isLoggingOut}
            loadingText="Logging out..."
            onClick={handleLogoutMB}
          >
            <IconMB name="close" size={16} />
            Logout
          </ButtonMB>
        </div>
      </aside>


      {/* Workspace content */}

      <div className="min-w-0 flex-1">
        <header className="
          sticky top-0 z-40
          flex min-h-[68px] min-w-0
          items-center justify-between gap-3
          border-b border-border-subtle
          bg-background/90 px-4
          backdrop-blur-xl
          sm:px-6 lg:px-8
        ">
          <div className="flex min-w-0 items-center gap-3">
            <button
              type="button"
              className="
                grid size-10 shrink-0 place-items-center
                rounded-lg border border-border
                bg-surface text-text-secondary
                transition-colors hover:border-brand-primary
                hover:text-text-primary lg:hidden
              "
              aria-label="Open navigation"
              aria-controls={sidebarId}
              aria-expanded={isSidebarOpen}
              onClick={() => {
                setIsSidebarOpen(
                  (current) => !current,
                );
              }}
            >
              <IconMB name="menu" size={20} />
            </button>

            <div className="min-w-0">
              <p className="truncate text-sm font-semibold text-text-primary">
                {title}
              </p>

              <p className="hidden text-xs text-text-muted sm:block">
                Hii Learn Workspace
              </p>
            </div>
          </div>


          <div className="flex shrink-0 items-center gap-3">
            <span className="hidden max-w-48 truncate text-sm font-medium text-text-secondary sm:block">
              {userNameMB}
            </span>

            <div className="hidden lg:block">
              <ButtonMB
                type="button"
                size="small"
                variant="secondary"
                isLoading={isLoggingOut}
                loadingText="..."
                onClick={handleLogoutMB}
              >
                Logout
              </ButtonMB>
            </div>
          </div>
        </header>


        <main
          id="main-content"
          className="
            mx-auto min-h-[calc(100vh-68px)]
            w-full max-w-[1440px] min-w-0
            px-4 py-6 sm:px-6 sm:py-8 lg:px-8
          "
          tabIndex={-1}
        >
          <Outlet />
        </main>
      </div>
    </div>
  );
}