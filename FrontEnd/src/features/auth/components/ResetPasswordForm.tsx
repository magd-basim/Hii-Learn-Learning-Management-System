import {
  useState,
  type FormEvent,
} from "react";

import {
  Link,
  useNavigate,
  useSearchParams,
} from "react-router-dom";

import {
  resetPasswordMB,
} from "../api/authApi";

import {
  handleApiErrorMB,
} from "../../../lib/axios";


export default function ResetPasswordFormMB() {
  const [searchParams] = useSearchParams();

  const navigate = useNavigate();

  const token = searchParams.get("token") ?? "";

  const [password, setPassword] = useState("");
  const [confirmation, setConfirmation] =
    useState("");

  const [error, setError] = useState("");

  const [isSubmitting, setIsSubmitting] =
    useState(false);

  async function handleSubmitMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    setError("");

    if (!token) {
      setError(
        "The password reset token is missing. Request a new reset link.",
      );
      return;
    }

    if (password !== confirmation) {
      setError(
        "Password confirmation does not match.",
      );
      return;
    }

    if (password.length < 8) {
      setError(
        "Password must contain at least 8 characters.",
      );
      return;
    }

    setIsSubmitting(true);

    try {
      await resetPasswordMB(
        token,
        password,
      );

      navigate("/login", {
        replace: true,
        state: {
          message: "Password updated successfully.",
        },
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
          Reset password
        </h1>

        <p className="mt-2 text-sm text-text-secondary">
          Choose a new password for your account.
        </p>
      </div>

      {!token && (
        <p
          className="form-error text-sm"
          role="alert"
        >
          The reset token is missing from this link.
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

      <label htmlFor="new-password">
        New password
      </label>

      <input
        id="new-password"
        name="new_password"
        type="password"
        autoComplete="new-password"
        value={password}
        onChange={(event) =>
          setPassword(event.target.value)
        }
        minLength={8}
        maxLength={128}
        required
      />

      <label htmlFor="confirm-new-password">
        Confirm new password
      </label>

      <input
        id="confirm-new-password"
        name="confirm_password"
        type="password"
        autoComplete="new-password"
        value={confirmation}
        onChange={(event) =>
          setConfirmation(event.target.value)
        }
        minLength={8}
        maxLength={128}
        required
      />

      <button
        type="submit"
        disabled={isSubmitting || !token}
      >
        {isSubmitting
          ? "Updating..."
          : "Update password"}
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