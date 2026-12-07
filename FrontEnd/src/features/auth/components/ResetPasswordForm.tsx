
import { useState, type FormEvent } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { resetPasswordMB } from "../../users/api/authApi";
import { handleApiErrorMB } from "../../../lib/axios";

export default function ResetPasswordFormMB() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();

  const token = searchParams.get("token") ?? "";

  const [password, setPassword] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmitMB(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");

    if (!token) {
      setError("The password reset token is missing.");
      return;
    }

    if (password !== confirmation) {
      setError("Password confirmation does not match.");
      return;
    }

    setIsSubmitting(true);

    try {
      await resetPasswordMB(token, password);
      navigate("/login", {
        replace: true,
        state: { message: "Password updated successfully." },
      });
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmitMB} className="auth-form">
      <h1>Reset password</h1>

      {error && <p className="form-error">{error}</p>}

      <label>New password</label>
      <input
        type="password"
        value={password}
        onChange={(event) => setPassword(event.target.value)}
        minLength={8}
        maxLength={128}
        required
      />

      <label>Confirm new password</label>
      <input
        type="password"
        value={confirmation}
        onChange={(event) => setConfirmation(event.target.value)}
        required
      />

      <button type="submit" disabled={isSubmitting}>
        {isSubmitting ? "Updating..." : "Update password"}
      </button>
    </form>
  );
}
