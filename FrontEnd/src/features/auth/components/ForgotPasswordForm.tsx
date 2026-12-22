import {
  useState,
  type FormEvent,
} from "react";

import { Link } from "react-router-dom";

import {
  requestPasswordResetMB,
} from "../api/authApi";

import {
  handleApiErrorMB,
} from "../../../lib/axios";


export default function ForgotPasswordFormMB() {
  const [email, setEmail] = useState("");

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const [isSubmitting, setIsSubmitting] =
    useState(false);

  async function handleSubmitMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      const result = await requestPasswordResetMB(
        email.trim(),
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
    <form
      onSubmit={handleSubmitMB}
      className="auth-form"
    >
      <div>
        <h1 className="text-2xl font-extrabold text-text-primary">
          Forgot password?
        </h1>

        <p className="mt-2 text-sm text-text-secondary">
          Enter your account email address to request a password reset link.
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

      <label htmlFor="forgot-password-email">
        Email address
      </label>

      <input
        id="forgot-password-email"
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
        disabled={isSubmitting}
      >
        {isSubmitting
          ? "Sending..."
          : "Send reset link"}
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