
import {
  createContext,
  useCallback,
  useContext,
  useMemo,
  useRef,
  useState,
  useEffect,
  type ReactNode,
} from "react";

import IconMB from "../common/Icon";

type ToastMB = {
  id: number;
  message: string;
  type: "success" | "error" | "info";
};

type ToastContextValueMB = {
  showToastMB: (
    message: string,
    type?: ToastMB["type"],
  ) => void;
};

const ToastContextMB =
  createContext<ToastContextValueMB | null>(null);

type ToastProviderPropsMB = {
  children: ReactNode;
};

type ToastItemPropsMB = {
  toast: ToastMB;
  onDismiss: (id: number) => void;
};

function ToastItemMB({
  toast,
  onDismiss,
}: ToastItemPropsMB) {
  useEffect(() => {
    const timeoutId = window.setTimeout(() => {
      onDismiss(toast.id);
    }, 5000);

    return () => {
      window.clearTimeout(timeoutId);
    };
  }, [toast.id, onDismiss]);

  const toneClassesMB = {
    success: "border-success/30 bg-success-bg text-success",
    error: "border-danger/30 bg-danger-bg text-danger",
    info: "border-info/30 bg-info-bg text-info",
  };

  const iconNamesMB = {
    success: "check-circle",
    error: "alert-circle",
    info: "info",
  } as const;

  return (
    <div
      className={[
        "flex min-w-0 items-start gap-3 rounded-xl border px-4 py-3 shadow-elevated",
        "animate-[toast-enter_180ms_ease-out]",
        toneClassesMB[toast.type],
      ].join(" ")}
      role={toast.type === "error" ? "alert" : "status"}
      aria-live={
        toast.type === "error" ? "assertive" : "polite"
      }
    >
      <IconMB
        name={iconNamesMB[toast.type]}
        size={19}
        className="mt-0.5 shrink-0"
      />

      <p className="min-w-0 flex-1 break-words text-sm leading-6 text-text-primary">
        {toast.message}
      </p>

      <button
        type="button"
        onClick={() => onDismiss(toast.id)}
        className="grid size-7 shrink-0 place-items-center rounded-md text-text-secondary transition-colors hover:bg-white/10 hover:text-text-primary"
        aria-label="Dismiss notification"
      >
        <IconMB
          name="close"
          size={16}
        />
      </button>
    </div>
  );
}

export function ToastProviderMB({
  children,
}: ToastProviderPropsMB) {
  const [toasts, setToasts] = useState<ToastMB[]>([]);

  const nextToastIdMB = useRef(0);

  const showToastMB = useCallback(
    (
      message: string,
      type: ToastMB["type"] = "info",
    ) => {
      if (!message.trim()) {
        return;
      }

      nextToastIdMB.current += 1;

      const id = nextToastIdMB.current;

      setToasts((current) => [
        ...current,
        {
          id,
          message,
          type,
        },
      ]);
    },
    [],
  );

  const dismissToastMB = useCallback((id: number) => {
    setToasts((current) =>
      current.filter((toast) => toast.id !== id),
    );
  }, []);

  const contextValue = useMemo(
    () => ({
      showToastMB,
    }),
    [showToastMB],
  );

  return (
    <ToastContextMB.Provider value={contextValue}>
      {children}

      <div
        className="pointer-events-none fixed inset-x-3 bottom-3 z-[200] grid gap-3 sm:inset-x-auto sm:right-5 sm:bottom-5 sm:w-[360px]"
        aria-label="Notifications"
      >
        {toasts.map((toast) => (
          <div
            key={toast.id}
            className="pointer-events-auto"
          >
            <ToastItemMB
              toast={toast}
              onDismiss={dismissToastMB}
            />
          </div>
        ))}
      </div>
    </ToastContextMB.Provider>
  );
}

export function useToastMB() {
  const context = useContext(ToastContextMB);

  if (!context) {
    throw new Error(
      "useToastMB must be used inside ToastProviderMB",
    );
  }

  return context;
}
