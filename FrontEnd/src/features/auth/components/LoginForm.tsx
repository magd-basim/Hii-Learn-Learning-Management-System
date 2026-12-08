import { useState, type FormEvent } from "react";
import { useLocation, useNavigate } from "react-router-dom";

import { useAuthMB } from "../context/AuthContext";
import { handleApiErrorMB } from "../../../lib/axios";

type LoginNavigationStateMB = {
  from?: {
    pathname?: string;
    search?: string;
    hash?: string;
  };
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

  async function handleSubmitMB(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setError("");
    setIsSubmitting(true);

    try {
      const result = await loginMB({
        email,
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

      const destination = locationState?.from ?? "/";

      navigate(destination, {
        replace: true,
      });
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmitMB} className="auth-form">
      <h1>Login</h1>

      {error && <p className="form-error">{error}</p>}

      <label htmlFor="login-email">Email</label>

      <input
        id="login-email"
        type="email"
        autoComplete="email"
        value={email}
        onChange={(event) => setEmail(event.target.value)}
        required
      />

      <label htmlFor="login-password">Password</label>

      <input
        id="login-password"
        type="password"
        autoComplete="current-password"
        value={password}
        onChange={(event) => setPassword(event.target.value)}
        required
      />

      <button type="submit" disabled={isSubmitting}>
        {isSubmitting ? "Signing in..." : "Login"}
      </button>
    </form>
  );
}
