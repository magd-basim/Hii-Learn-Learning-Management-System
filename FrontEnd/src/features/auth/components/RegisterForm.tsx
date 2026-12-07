
import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { registerUserMB } from "../../users/api/authApi";
import { handleApiErrorMB } from "../../../lib/axios";

export default function RegisterFormMB() {
  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    username: "",
    email: "",
    first_name: "",
    last_name: "",
    password: "",
    confirm_password: "",
  });

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  function updateFieldMB(
    field: keyof typeof formData,
    value: string,
  ) {
    setFormData((current) => ({
      ...current,
      [field]: value,
    }));
  }

  async function handleSubmitMB(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setMessage("");

    if (formData.password !== formData.confirm_password) {
      setError("Password confirmation does not match.");
      return;
    }

    if (formData.password.length < 8) {
      setError("Password must contain at least 8 characters.");
      return;
    }

    setIsSubmitting(true);

    try {
      await registerUserMB({
        username: formData.username,
        email: formData.email,
        first_name: formData.first_name,
        last_name: formData.last_name,
        password: formData.password,
      });

      setMessage(
        "Your account was created. Check your email to verify your account.",
      );

      navigate("/verify-email", {
        state: { email: formData.email },
      });
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmitMB} className="auth-form">
      <h1>Create account</h1>

      {error && <p className="form-error">{error}</p>}
      {message && <p className="form-success">{message}</p>}

      <label>Username</label>
      <input
        value={formData.username}
        onChange={(event) =>
          updateFieldMB("username", event.target.value)
        }
        minLength={3}
        maxLength={50}
        required
      />

      <label>Email</label>
      <input
        type="email"
        value={formData.email}
        onChange={(event) =>
          updateFieldMB("email", event.target.value)
        }
        required
      />

      <label>First name</label>
      <input
        value={formData.first_name}
        onChange={(event) =>
          updateFieldMB("first_name", event.target.value)
        }
        maxLength={100}
        required
      />

      <label>Last name</label>
      <input
        value={formData.last_name}
        onChange={(event) =>
          updateFieldMB("last_name", event.target.value)
        }
        maxLength={100}
        required
      />

      <label>Password</label>
      <input
        type="password"
        autoComplete="new-password"
        value={formData.password}
        onChange={(event) =>
          updateFieldMB("password", event.target.value)
        }
        minLength={8}
        maxLength={128}
        required
      />

      <label>Confirm password</label>
      <input
        type="password"
        autoComplete="new-password"
        value={formData.confirm_password}
        onChange={(event) =>
          updateFieldMB("confirm_password", event.target.value)
        }
        required
      />

      <button type="submit" disabled={isSubmitting}>
        {isSubmitting ? "Creating account..." : "Register"}
      </button>
    </form>
  );
}
