
import LoadingSpinnerMB from "./LoadingSpinner";

export default function PageLoaderMB() {
  return (
    <main
      className="grid min-h-[60vh] place-items-center px-4 py-12"
      aria-label="Page loading"
    >
      <div className="flex flex-col items-center gap-5">
        <div className="grid size-16 place-items-center rounded-2xl border border-brand-primary/20 bg-brand-primary-soft shadow-glow">
          <span className="size-7 animate-spin rounded-full border-[3px] border-brand-secondary/20 border-t-brand-primary" />
        </div>

        <LoadingSpinnerMB
          label="Loading page..."
          size="medium"
        />
      </div>
    </main>
  );
}
