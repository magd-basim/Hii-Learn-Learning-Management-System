
import { Link } from "react-router-dom";
import { ArrowLeft, LockKeyhole, ShieldAlert } from "lucide-react";

export default function UnauthorizedPageMB() {
  return (
    <main
      className="relative flex min-h-[70vh] items-center justify-center overflow-hidden bg-background px-5 py-16 text-center"
      aria-labelledby="unauthorized-title"
    >
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 overflow-hidden"
      >
        <div className="absolute left-1/2 top-1/2 size-[420px] -translate-x-1/2 -translate-y-1/2 rounded-full bg-danger/5 blur-[110px]" />
        <div className="absolute bottom-0 right-0 size-72 rounded-full bg-brand-primary/10 blur-[100px]" />
      </div>

      <section className="relative z-10 mx-auto flex w-full max-w-xl flex-col items-center">
        <div className="relative mb-8 flex size-24 items-center justify-center rounded-3xl border border-danger/20 bg-danger/10 shadow-card">
          <LockKeyhole
            size={40}
            strokeWidth={1.5}
            className="text-danger"
            aria-hidden="true"
          />

          <span className="absolute -bottom-2 -right-2 flex size-9 items-center justify-center rounded-xl border border-border bg-surface text-warning shadow-card">
            <ShieldAlert size={18} aria-hidden="true" />
          </span>
        </div>

        <p className="mb-3 text-sm font-semibold tracking-[0.2em] text-danger">
          ACCESS RESTRICTED
        </p>

        <h1
          id="unauthorized-title"
          className="text-balance text-3xl font-bold tracking-tight text-text-primary sm:text-4xl"
        >
          Access denied
        </h1>

        <p className="mt-4 max-w-md text-sm leading-7 text-text-muted sm:text-base">
          You do not have the required permission to access
          this resource. If you believe this is a mistake,
          contact your system administrator.
        </p>

        <Link
          to="/"
          className="mt-8 inline-flex min-h-11 items-center justify-center gap-2 rounded-xl border border-border bg-surface-elevated px-6 py-3 text-sm font-semibold text-text-primary transition-all duration-200 hover:border-brand-primary/50 hover:bg-surface-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-border-focus focus-visible:ring-offset-2 focus-visible:ring-offset-background"
        >
          <ArrowLeft size={17} aria-hidden="true" />
          Return to home
        </Link>

        <p className="mt-8 text-xs text-text-disabled">
          Hii Learn · Learning Management System
        </p>
      </section>
    </main>
  );
}
