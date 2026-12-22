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

import {
  getGoogleLinkAuthorizationUrlMB,
} from "../api/authApi";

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


type GoogleButtonModeMB =
  | "login"
  | "link";


type GoogleLoginButtonPropsMB = {
  mode?: GoogleButtonModeMB;
  onLinkedMB?: () => void | Promise<void>;
};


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

  const payload =
    value as Partial<ExternalLoginResponseMB>;

  return (
    typeof payload.message === "string" &&
    typeof payload.linked === "boolean"
  );
}


function getGoogleAuthorizationUrlMB(
  value: string,
): string {
  const authorizationUrl = new URL(value);

  if (
    authorizationUrl.protocol !== "https:" ||
    authorizationUrl.hostname !== "accounts.google.com"
  ) {
    throw new Error(
      "The Google authorization URL is not trusted.",
    );
  }

  return authorizationUrl.toString();
}


export default function GoogleLoginButtonMB({
  mode = "login",
  onLinkedMB,
}: GoogleLoginButtonPropsMB) {
  const navigate = useNavigate();
  const location = useLocation();

  const {
    completeExternalLoginMB,
  } = useAuthMB();

  const locationState =
    location.state as LoginNavigationStateMB | null;

  const popupRefMB = useRef<Window | null>(null);

  const popupMonitorRefMB = useRef<number | null>(
    null,
  );

  const [isSubmitting, setIsSubmitting] =
    useState(false);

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


  const monitorPopupMB = useCallback(
    (popup: Window) => {
      stopPopupMonitorMB();

      popupMonitorRefMB.current =
        window.setInterval(() => {
          if (!popup.closed) {
            return;
          }

          if (popupRefMB.current !== popup) {
            return;
          }

          stopPopupMonitorMB();

          popupRefMB.current = null;

          setIsSubmitting(false);

          setError(
            "The Google sign-in window was closed before authentication completed.",
          );
        }, 400);
    },
    [stopPopupMonitorMB],
  );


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

      if (
        !isGoogleCallbackPayloadMB(
          message.payload,
        )
      ) {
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

      if (mode === "link") {
        if (!payload.linked) {
          setIsSubmitting(false);

          setError(
            payload.message ||
            "Google account linking could not be completed.",
          );

          return;
        }

        try {
          await onLinkedMB?.();

          setStatus(
            "Google account linked successfully.",
          );
        } catch (requestError) {
          setError(
            handleApiErrorMB(requestError),
          );
        } finally {
          setIsSubmitting(false);
        }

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
            challengeToken:
              payload.challenge_token,

            method:
              payload.method ?? undefined,

            from:
              locationState?.from,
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
          {
            replace: true,
          },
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
    mode,
    navigate,
    onLinkedMB,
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
      "about:blank",
      "hii-learn-google-auth",
      "popup=yes,width=520,height=680",
    );

    if (!popup) {
      setError(
        "The Google authentication window was blocked. Allow pop-ups and try again.",
      );

      return;
    }

    popupRefMB.current = popup;

    setIsSubmitting(true);

    popup.focus();

    monitorPopupMB(popup);

    if (mode === "login") {
      popup.location.replace(
        `${API_BASE_URL}/auth/google/login`,
      );

      return;
    }

    void (async () => {
      try {
        const result =
          await getGoogleLinkAuthorizationUrlMB();

        const authorizationUrl =
          getGoogleAuthorizationUrlMB(
            result.authorization_url,
          );

        if (popup.closed) {
          return;
        }

        popup.location.replace(
          authorizationUrl,
        );
      } catch (requestError) {
        stopPopupMonitorMB();

        if (popupRefMB.current === popup) {
          popupRefMB.current = null;
        }

        if (!popup.closed) {
          popup.close();
        }

        setIsSubmitting(false);

        setError(
          handleApiErrorMB(requestError),
        );
      }
    })();
  }


  const buttonLabel =
    mode === "link"
      ? "Connect Google account"
      : "Continue with Google";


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
          : buttonLabel}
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