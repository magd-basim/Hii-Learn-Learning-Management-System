import {
  useState,
  type FormEvent,
} from "react";

import {
  Link,
  useLocation,
  useNavigate,
} from "react-router-dom";

import { useAuthMB } from "../context/AuthContext";

import {
  handleApiErrorMB,
} from "../../../lib/axios";


type TwoFactorNavigationStateMB = {
  challengeToken?: string;
  method?: string;
  from?: {
    pathname?: string;
    search?: string;
    hash?: string;
  };
};


export default function TwoFactorVerificationFormMB() {
  const location = useLocation();
  const navigate = useNavigate();

  const { verifyTwoFactorMB } = useAuthMB();

  const state =
    location.state as TwoFactorNavigationStateMB | null;

  const [code, setCode] = useState("");
  const [recoveryCode, setRecoveryCode] = useState("");

  const [useRecoveryCode, setUseRecoveryCode] =
    useState(false);

  const [error, setError] = useState("");

  const [isSubmitting, setIsSubmitting] =
    useState(false);

  const methodLabel =
    state?.method === "totp"
      ? "Authenticator app"
      : state?.method === "email"
        ? "Email verification"
        : "Configured verification method";

  async function handleSubmitMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    setError("");

    if (!state?.challengeToken) {
      setError(
        "The authentication challenge is missing. Please sign in again.",
      );
      return;
    }

    if (
      useRecoveryCode &&
      !recoveryCode.trim()
    ) {
      setError("Enter a recovery code.");
      return;
    }

    if (
      !useRecoveryCode &&
      !/^\d{6}$/.test(code)
    ) {
      setError(
        "Enter the six-digit verification code.",
      );
      return;
    }

    setIsSubmitting(true);

    try {
      await verifyTwoFactorMB({
        challenge_token: state.challengeToken,

        ...(useRecoveryCode
          ? {
              recovery_code: recoveryCode.trim(),
            }
          : {
              code: code.trim(),
            }),
      });

      const destination =
        state.from ?? "/";

      navigate(destination, {
        replace: true,
      });
    } catch (requestError) {
      setError(
        handleApiErrorMB(requestError),
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form
      onSubmit={handleSubmitMB}
      className="auth-form"
    >
      <div>
        <h1 className="text-2xl font-extrabold text-text-primary">
          Two-factor verification
        </h1>

        <p className="mt-2 text-sm text-text-secondary">
          Complete the second verification step to access your account.
        </p>

        <p className="mt-3 text-sm text-text-muted">
          Verification method:{" "}
          <span className="font-semibold text-brand-secondary">
            {methodLabel}
          </span>
        </p>
      </div>

      {!state?.challengeToken && (
        <p
          className="form-error text-sm"
          role="alert"
        >
          This verification session is no longer available.
          Sign in again to create a new challenge.
        </p>
      )}

      {error && (
        <p
          className="form-error text-sm"
          role="alert"
        >
          {error}
        </p>
      )}

      {!useRecoveryCode ? (
        <>
          <label htmlFor="two-factor-code">
            Six-digit verification code
          </label>

          <input
            id="two-factor-code"
            name="code"
            type="text"
            inputMode="numeric"
            autoComplete="one-time-code"
            pattern="[0-9]{6}"
            value={code}
            onChange={(event) =>
              setCode(
                event.target.value
                  .replace(/\D/g, "")
                  .slice(0, 6),
              )
            }
            minLength={6}
            maxLength={6}
            required
          />
        </>
      ) : (
        <>
          <label htmlFor="recovery-code">
            Recovery code
          </label>

          <input
            id="recovery-code"
            name="recovery_code"
            type="text"
            autoComplete="off"
            value={recoveryCode}
            onChange={(event) =>
              setRecoveryCode(event.target.value)
            }
            required
          />
        </>
      )}

      <button
        type="submit"
        disabled={
          isSubmitting ||
          !state?.challengeToken
        }
      >
        {isSubmitting
          ? "Verifying..."
          : "Verify and continue"}
      </button>

      <button
        type="button"
        className="button-secondary"
        disabled={isSubmitting}
        onClick={() =>
          setUseRecoveryCode(
            (current) => !current,
          )
        }
      >
        {useRecoveryCode
          ? "Use verification code"
          : "Use recovery code"}
      </button>

      <Link
        to="/login"
        className="text-center text-sm font-semibold text-brand-secondary hover:text-brand-primary-hover"
      >
        Return to sign in
      </Link>
    </form>
  );
}