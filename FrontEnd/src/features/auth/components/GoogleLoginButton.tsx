import {
  useCallback,
  useEffect,
  useRef,
  useState,
} from "react";

import {
  useLocation,
  useNavigate,
} from "react-router-dom";

import { useAuthMB } from "../context/AuthContext";

import type {
  ExternalLoginResponseMB,
} from "../types/authTypes";

import {
  handleApiErrorMB,
} from "../../../lib/axios";


const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ??
  "http://localhost:8000/api/v1"
).replace(/\/+$/, "");


type LoginNavigationStateMB = {
  from?: {
    pathname?: string;
    search?: string;
    hash?: string;
  };
};


type GoogleCallbackMessageMB = {
  type?: unknown;
  payload?: unknown;
};


function isGoogleCallbackPayloadMB(
  value: unknown,
): value is ExternalLoginResponseMB {
  if (!value || typeof value !== "object") {
    return false;
  }

  const payload = value as Partial<ExternalLoginResponseMB>;

  return (
    typeof payload.message === "string" &&
    typeof payload.linked === "boolean"
  );
}


export default function GoogleLoginButtonMB() {
  const navigate = useNavigate();
  const location = useLocation();

  const { completeExternalLoginMB } = useAuthMB();

  const locationState =
    location.state as LoginNavigationStateMB | null;

  const popupRefMB = useRef<Window | null>(null);

  const popupMonitorRefMB = useRef<number | null>(null);

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");

  const stopPopupMonitorMB = useCallback(() => {
    if (popupMonitorRefMB.current !== null) {
      window.clearInterval(
        popupMonitorRefMB.current,
      );

      popupMonitorRefMB.current = null;
    }
  }, []);

  useEffect(() => {
    async function handleGoogleMessageMB(
      event: MessageEvent<unknown>,
    ) {
      const popup = popupRefMB.current;

      if (!popup || event.source !== popup) {
        return;
      }

      let expectedOrigin: string;

      try {
        expectedOrigin = new URL(
          API_BASE_URL,
          window.location.origin,
        ).origin;
      } catch {
        return;
      }

      if (event.origin !== expectedOrigin) {
        return;
      }

      if (
        !event.data ||
        typeof event.data !== "object"
      ) {
        return;
      }

      const message =
        event.data as GoogleCallbackMessageMB;

      if (
        message.type !== "HII_LEARN_GOOGLE_AUTH"
      ) {
        return;
      }

      popupRefMB.current = null;

      stopPopupMonitorMB();

      popup.close();

      if (!isGoogleCallbackPayloadMB(message.payload)) {
        setIsSubmitting(false);
        setError(
          "Google returned an invalid authentication response.",
        );
        return;
      }

      const payload = message.payload;

      if (payload.error) {
        setIsSubmitting(false);
        setError(payload.message);
        return;
      }

      if (payload.linked) {
        setIsSubmitting(false);
        setStatus(payload.message);
        return;
      }

      if (payload.requires_two_factor) {
        if (!payload.challenge_token) {
          setIsSubmitting(false);
          setError(
            "The two-factor authentication challenge is incomplete.",
          );
          return;
        }

        setIsSubmitting(false);

        navigate("/two-factor", {
          state: {
            challengeToken: payload.challenge_token,
            method: payload.method ?? undefined,
            from: locationState?.from,
          },
          replace: true,
        });

        return;
      }

      if (
        !payload.access_token ||
        !payload.refresh_token
      ) {
        setIsSubmitting(false);
        setError(
          payload.message ||
          "Google authentication did not return login tokens.",
        );
        return;
      }

      try {
        await completeExternalLoginMB({
          access_token: payload.access_token,
          refresh_token: payload.refresh_token,
        });

        navigate(
          locationState?.from ?? "/",
          { replace: true },
        );
      } catch (requestError) {
        setError(
          handleApiErrorMB(requestError),
        );
      } finally {
        setIsSubmitting(false);
      }
    }

    window.addEventListener(
      "message",
      handleGoogleMessageMB,
    );

    return () => {
      window.removeEventListener(
        "message",
        handleGoogleMessageMB,
      );

      stopPopupMonitorMB();

      popupRefMB.current?.close();
      popupRefMB.current = null;
    };
  }, [
    completeExternalLoginMB,
    locationState?.from,
    navigate,
    stopPopupMonitorMB,
  ]);

  function handleGoogleLoginMB() {
    setError("");
    setStatus("");

    if (
      popupRefMB.current &&
      !popupRefMB.current.closed
    ) {
      popupRefMB.current.focus();
      return;
    }

    const popup = window.open(
      `${API_BASE_URL}/auth/google/login`,
      "hii-learn-google-login",
      "popup=yes,width=520,height=680",
    );

    if (!popup) {
      setError(
        "The Google sign-in window was blocked. Allow pop-ups and try again.",
      );
      return;
    }

    popupRefMB.current = popup;

    setIsSubmitting(true);

    popup.focus();

    popupMonitorRefMB.current = window.setInterval(
      () => {
        if (popup.closed) {
          stopPopupMonitorMB();

          popupRefMB.current = null;

          setIsSubmitting(false);

          setError(
            "The Google sign-in window was closed before authentication completed.",
          );
        }
      },
      400,
    );
  }

  return (
    <div className="grid gap-3">
      <button
        type="button"
        onClick={handleGoogleLoginMB}
        disabled={isSubmitting}
        aria-busy={isSubmitting}
        className="
          inline-flex min-h-11 w-full items-center
          justify-center gap-3 rounded-lg
          border border-border-strong
          bg-surface-elevated px-4 py-3
          text-sm font-semibold text-text-primary
          transition-colors hover:bg-surface-hover
          disabled:cursor-wait disabled:opacity-60
        "
      >
        <span
          aria-hidden="true"
          className="
            grid size-6 place-items-center
            rounded-full bg-white text-sm
            font-extrabold text-[#4285F4]
          "
        >
          G
        </span>

        {isSubmitting
          ? "Connecting to Google..."
          : "Continue with Google"}
      </button>

      {error && (
        <p
          className="form-error text-sm"
          role="alert"
        >
          {error}
        </p>
      )}

      {status && (
        <p
          className="form-success text-sm"
          role="status"
        >
          {status}
        </p>
      )}
    </div>
  );
}