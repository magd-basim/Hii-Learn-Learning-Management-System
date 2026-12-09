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

  return (
    <div
      className={`toast toast-${toast.type}`}
      role={toast.type === "error" ? "alert" : "status"}
      aria-live={
        toast.type === "error" ? "assertive" : "polite"
      }
    >
      <span>{toast.message}</span>

      <button
        type="button"
        onClick={() => onDismiss(toast.id)}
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
        className="toast-container"
        aria-label="Notifications"
      >
        {toasts.map((toast) => (
          <ToastItemMB
            key={toast.id}
            toast={toast}
            onDismiss={dismissToastMB}
          />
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