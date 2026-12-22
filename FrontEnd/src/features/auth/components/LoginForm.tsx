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


type LoginNavigationStateMB = {
  from?: {
    pathname?: string;
    search?: string;
    hash?: string;
  };
  message?: string;
};


export default function LoginFormMB() {
  const { loginMB } = useAuthMB();

  const navigate = useNavigate();
  const location = useLocation();

  const locationState =
    location.state as LoginNavigationStateMB | null;

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmitMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    setError("");
    setIsSubmitting(true);

    try {
      const result = await loginMB({
        email: email.trim(),
        password,
      });

      if ("requires_two_factor" in result) {
        navigate("/two-factor", {
          state: {
            challengeToken: result.challenge_token,
            method: result.method,
            from: locationState?.from,
          },
        });

        return;
      }

      const destination =
        locationState?.from ?? "/";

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
      <div className="mb-2">
        <p className="text-xs font-semibold uppercase tracking-[0.18em] text-brand-secondary">
          Hii Learn Account
        </p>

        <h1 className="mt-2 text-2xl font-extrabold tracking-tight text-text-primary">
          Welcome back
        </h1>

        <p className="mt-2 text-sm text-text-secondary">
          Sign in to continue your learning journey.
        </p>
      </div>

      {locationState?.message && (
        <p
          className="form-success text-sm"
          role="status"
        >
          {locationState.message}
        </p>
      )}

      {error && (
        <p
          id="login-error"
          className="form-error text-sm"
          role="alert"
        >
          {error}
        </p>
      )}

      <label htmlFor="login-email">
        Email address
      </label>

      <input
        id="login-email"
        name="email"
        type="email"
        autoComplete="email"
        value={email}
        onChange={(event) => setEmail(event.target.value)}
        aria-invalid={Boolean(error)}
        aria-describedby={
          error ? "login-error" : undefined
        }
        required
      />

      <label htmlFor="login-password">
        Password
      </label>

      <input
        id="login-password"
        name="password"
        type="password"
        autoComplete="current-password"
        value={password}
        onChange={(event) => setPassword(event.target.value)}
        aria-invalid={Boolean(error)}
        aria-describedby={
          error ? "login-error" : undefined
        }
        required
      />

      <div className="flex justify-end">
        <Link
          to="/forgot-password"
          className="text-sm font-semibold text-brand-secondary transition-colors hover:text-brand-primary-hover"
        >
          Forgot password?
        </Link>
      </div>

      <button
        type="submit"
        disabled={isSubmitting}
      >
        {isSubmitting
          ? "Signing in..."
          : "Sign in"}
      </button>

      <p className="pt-2 text-center text-sm text-text-secondary">
        New to Hii Learn?{" "}
        <Link
          to="/register"
          className="font-semibold text-brand-secondary hover:text-brand-primary-hover"
        >
          Create an account
        </Link>
      </p>
    </form>
  );
}