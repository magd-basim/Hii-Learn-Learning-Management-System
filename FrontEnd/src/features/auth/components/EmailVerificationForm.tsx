
import { useState, type FormEvent } from "react";
import { useLocation, useSearchParams } from "react-router-dom";
import {
  confirmEmailVerificationMB,
  resendEmailVerificationMB,
} from "../../users/api/authApi";
import { handleApiErrorMB } from "../../../lib/axios";

export default function EmailVerificationFormMB() {
  const [searchParams] = useSearchParams();
  const location = useLocation();

  const locationState = location.state as
    | { email?: string }
    | null;

  const [email, setEmail] = useState(locationState?.email ?? "");
  const [token, setToken] = useState(
    searchParams.get("token") ?? "",
  );

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleConfirmMB(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      const result = await confirmEmailVerificationMB(token);
      setMessage(result.message);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleResendMB() {
    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      const result = await resendEmailVerificationMB(email);
      setMessage(result.message);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <section className="auth-form">
      <h1>Email verification</h1>

      {error && <p className="form-error">{error}</p>}
      {message && <p className="form-success">{message}</p>}

      <form onSubmit={handleConfirmMB}>
        <label>Verification token</label>
        <input
          value={token}
          onChange={(event) => setToken(event.target.value)}
          minLength={32}
          maxLength={512}
          required
        />

        <button type="submit" disabled={isSubmitting}>
          Confirm email
        </button>
      </form>

      <div className="form-divider" />

      <label>Email address</label>
      <input
        type="email"
        value={email}
        onChange={(event) => setEmail(event.target.value)}
        required
      />

      <button
        type="button"
        onClick={handleResendMB}
        disabled={isSubmitting || !email}
      >
        Resend verification email
      </button>
    </section>
  );
}
