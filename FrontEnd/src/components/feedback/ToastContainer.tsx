import {
  createContext,
  useCallback,
  useContext,
  useMemo,
  useState,
  type ReactNode,
} from "react";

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

const ToastContextMB = createContext<ToastContextValueMB | null>(
  null,
);

type ToastProviderPropsMB = {
  children: ReactNode;
};

export function ToastProviderMB({
  children,
}: ToastProviderPropsMB) {
  const [toasts, setToasts] = useState<ToastMB[]>([]);

  const showToastMB = useCallback(
    (message: string, type: ToastMB["type"] = "info") => {
      const id = Date.now() + Math.random();

      setToasts((current) => [
        ...current,
        { id, message, type },
      ]);
    },
    [],
  );

  const contextValue = useMemo(
    () => ({ showToastMB }),
    [showToastMB],
  );

  function dismissToastMB(id: number) {
    setToasts((current) =>
      current.filter((toast) => toast.id !== id),
    );
  }

  return (
    <ToastContextMB.Provider value={contextValue}>
      {children}

      <div className="toast-container" aria-live="polite">
        {toasts.map((toast) => (
          <div
            key={toast.id}
            className={`toast toast-${toast.type}`}
          >
            <span>{toast.message}</span>
            <button
              type="button"
              onClick={() => dismissToastMB(toast.id)}
              aria-label="Dismiss notification"
            >
              ×
            </button>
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
