
import { Link } from "react-router-dom";
import { ArrowLeft, Compass, SearchX } from "lucide-react";

export default function NotFoundPageMB() {
  return (
    <main
      className="relative flex min-h-[70vh] items-center justify-center overflow-hidden bg-background px-5 py-16 text-center"
      aria-labelledby="not-found-title"
    >
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 overflow-hidden"
      >
        <div className="absolute left-1/2 top-1/2 size-[420px] -translate-x-1/2 -translate-y-1/2 rounded-full bg-brand-primary/10 blur-[110px]" />
        <div className="absolute left-1/4 top-1/4 size-48 rounded-full bg-brand-primary/5 blur-3xl" />
      </div>

      <section className="relative z-10 mx-auto flex w-full max-w-xl flex-col items-center">
        <div className="relative mb-8 flex size-24 items-center justify-center rounded-3xl border border-brand-primary/20 bg-brand-primary/10 shadow-glow">
          <Compass
            size={42}
            strokeWidth={1.5}
            className="text-brand-secondary"
            aria-hidden="true"
          />

          <span className="absolute -bottom-2 -right-2 flex size-9 items-center justify-center rounded-xl border border-border bg-surface text-danger shadow-card">
            <SearchX size={18} aria-hidden="true" />
          </span>
        </div>

        <p className="mb-3 text-sm font-semibold tracking-[0.2em] text-brand-secondary">
          ERROR 404
        </p>

        <h1
          id="not-found-title"
          className="text-balance text-3xl font-bold tracking-tight text-text-primary sm:text-4xl"
        >
          Page not found
        </h1>

        <p className="mt-4 max-w-md text-sm leading-7 text-text-muted sm:text-base">
          The page you are looking for may have been moved,
          removed, or is temporarily unavailable.
        </p>

        <Link
          to="/"
          className="mt-8 inline-flex min-h-11 items-center justify-center gap-2 rounded-xl bg-brand-primary px-6 py-3 text-sm font-semibold text-white shadow-soft transition-all duration-200 hover:-translate-y-0.5 hover:bg-brand-primary-hover hover:shadow-glow focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-border-focus focus-visible:ring-offset-2 focus-visible:ring-offset-background"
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
