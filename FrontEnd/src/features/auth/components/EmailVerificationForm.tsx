import {
  useState,
  type FormEvent,
} from "react";

import {
  Link,
  useLocation,
  useSearchParams,
} from "react-router-dom";

import {
  confirmEmailVerificationMB,
  resendEmailVerificationMB,
} from "../api/authApi";

import {
  handleApiErrorMB,
} from "../../../lib/axios";


export default function EmailVerificationFormMB() {
  const [searchParams] = useSearchParams();
  const location = useLocation();

  const locationState = location.state as
    | { email?: string }
    | null;

  const [email, setEmail] = useState(
    locationState?.email ?? "",
  );

  const [token, setToken] = useState(
    searchParams.get("token") ?? "",
  );

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const [isSubmitting, setIsSubmitting] =
    useState(false);

  async function handleConfirmMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      const result =
        await confirmEmailVerificationMB(
          token.trim(),
        );

      setMessage(result.message);
    } catch (requestError) {
      setError(
        handleApiErrorMB(requestError),
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleResendMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    setError("");
    setMessage("");

    const normalizedEmail = email.trim();

    if (!normalizedEmail) {
      setError("Enter your email address.");
      return;
    }

    setIsSubmitting(true);

    try {
      const result =
        await resendEmailVerificationMB(
          normalizedEmail,
        );

      setMessage(result.message);
    } catch (requestError) {
      setError(
        handleApiErrorMB(requestError),
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <section className="auth-form">
      <div>
        <h1 className="text-2xl font-extrabold text-text-primary">
          Verify your email
        </h1>

        <p className="mt-2 text-sm text-text-secondary">
          Confirm your email address to activate your account.
        </p>
      </div>

      {error && (
        <p
          className="form-error text-sm"
          role="alert"
        >
          {error}
        </p>
      )}

      {message && (
        <p
          className="form-success text-sm"
          role="status"
        >
          {message}
        </p>
      )}

      <form
        onSubmit={handleConfirmMB}
        className="grid gap-3"
      >
        <label htmlFor="verification-token">
          Verification token
        </label>

        <input
          id="verification-token"
          name="token"
          autoComplete="off"
          value={token}
          onChange={(event) =>
            setToken(event.target.value)
          }
          minLength={32}
          maxLength={512}
          required
        />

        <button
          type="submit"
          disabled={isSubmitting}
        >
          {isSubmitting
            ? "Verifying..."
            : "Confirm email"}
        </button>
      </form>

      <div className="flex items-center gap-3 py-1">
        <span className="h-px flex-1 bg-border" />
        <span className="text-xs text-text-muted">
          Need another email?
        </span>
        <span className="h-px flex-1 bg-border" />
      </div>

      <form
        onSubmit={handleResendMB}
        className="grid gap-3"
      >
        <label htmlFor="verification-email">
          Email address
        </label>

        <input
          id="verification-email"
          name="email"
          type="email"
          autoComplete="email"
          value={email}
          onChange={(event) =>
            setEmail(event.target.value)
          }
          required
        />

        <button
          type="submit"
          className="button-secondary"
          disabled={isSubmitting}
        >
          {isSubmitting
            ? "Sending..."
            : "Resend verification email"}
        </button>
      </form>

      <Link
        to="/login"
        className="text-center text-sm font-semibold text-brand-secondary hover:text-brand-primary-hover"
      >
        Return to sign in
      </Link>
    </section>
  );
}