
import { useState, type FormEvent } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { useAuthMB } from "../context/AuthContext";
import { handleApiErrorMB } from "../../../lib/axios";

export default function TwoFactorVerificationFormMB() {
  const location = useLocation();
  const navigate = useNavigate();
  const { verifyTwoFactorMB } = useAuthMB();

  const state = location.state as
    | { challengeToken?: string; method?: string }
    | null;

  const [code, setCode] = useState("");
  const [recoveryCode, setRecoveryCode] = useState("");
  const [useRecoveryCode, setUseRecoveryCode] = useState(false);
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmitMB(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");

    if (!state?.challengeToken) {
      setError("The authentication challenge is missing. Please log in again.");
      return;
    }

    setIsSubmitting(true);

    try {
      await verifyTwoFactorMB({
        challenge_token: state.challengeToken,
        ...(useRecoveryCode
          ? { recovery_code: recoveryCode }
          : { code }),
      });

      navigate("/", { replace: true });
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmitMB} className="auth-form">
      <h1>Two-factor verification</h1>

      <p>
        Verification method: {state?.method ?? "Configured method"}
      </p>

      {error && <p className="form-error">{error}</p>}

      {!useRecoveryCode ? (
        <>
          <label>Verification code</label>
          <input
            value={code}
            onChange={(event) => setCode(event.target.value)}
            minLength={6}
            maxLength={6}
            required
          />
        </>
      ) : (
        <>
          <label>Recovery code</label>
          <input
            value={recoveryCode}
            onChange={(event) =>
              setRecoveryCode(event.target.value)
            }
            required
          />
        </>
      )}

      <button type="submit" disabled={isSubmitting}>
        {isSubmitting ? "Verifying..." : "Verify"}
      </button>

      <button
        type="button"
        className="button-secondary"
        onClick={() => setUseRecoveryCode((current) => !current)}
      >
        {useRecoveryCode
          ? "Use verification code"
          : "Use recovery code"}
      </button>
    </form>
  );
}
