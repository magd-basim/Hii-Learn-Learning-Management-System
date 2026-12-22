import {
  useState,
  type FormEvent,
} from "react";

import {
  Link,
  useNavigate,
} from "react-router-dom";

import {
  registerUserMB,
} from "../api/authApi";

import {
  handleApiErrorMB,
} from "../../../lib/axios";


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

  async function handleSubmitMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    setError("");

    if (
      formData.password !==
      formData.confirm_password
    ) {
      setError(
        "Password confirmation does not match.",
      );
      return;
    }

    if (formData.password.length < 8) {
      setError(
        "Password must contain at least 8 characters.",
      );
      return;
    }

    setIsSubmitting(true);

    try {
      await registerUserMB({
        username: formData.username.trim(),
        email: formData.email.trim(),
        first_name: formData.first_name.trim(),
        last_name: formData.last_name.trim(),
        password: formData.password,
      });

      navigate("/verify-email", {
        state: {
          email: formData.email.trim(),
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
      <div className="mb-2">
        <p className="text-xs font-semibold uppercase tracking-[0.18em] text-brand-secondary">
          Join Hii Learn
        </p>

        <h1 className="mt-2 text-2xl font-extrabold tracking-tight text-text-primary">
          Create your account
        </h1>

        <p className="mt-2 text-sm text-text-secondary">
          Create an account to access your learning workspace.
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

      <label htmlFor="register-username">
        Username
      </label>

      <input
        id="register-username"
        name="username"
        autoComplete="username"
        value={formData.username}
        onChange={(event) =>
          updateFieldMB(
            "username",
            event.target.value,
          )
        }
        minLength={3}
        maxLength={50}
        required
      />

      <label htmlFor="register-email">
        Email address
      </label>

      <input
        id="register-email"
        name="email"
        type="email"
        autoComplete="email"
        value={formData.email}
        onChange={(event) =>
          updateFieldMB(
            "email",
            event.target.value,
          )
        }
        required
      />

      <label htmlFor="register-first-name">
        First name
      </label>

      <input
        id="register-first-name"
        name="first_name"
        autoComplete="given-name"
        value={formData.first_name}
        onChange={(event) =>
          updateFieldMB(
            "first_name",
            event.target.value,
          )
        }
        maxLength={100}
        required
      />

      <label htmlFor="register-last-name">
        Last name
      </label>

      <input
        id="register-last-name"
        name="last_name"
        autoComplete="family-name"
        value={formData.last_name}
        onChange={(event) =>
          updateFieldMB(
            "last_name",
            event.target.value,
          )
        }
        maxLength={100}
        required
      />

      <label htmlFor="register-password">
        Password
      </label>

      <input
        id="register-password"
        name="password"
        type="password"
        autoComplete="new-password"
        value={formData.password}
        onChange={(event) =>
          updateFieldMB(
            "password",
            event.target.value,
          )
        }
        minLength={8}
        maxLength={128}
        required
      />

      <label htmlFor="register-confirm-password">
        Confirm password
      </label>

      <input
        id="register-confirm-password"
        name="confirm_password"
        type="password"
        autoComplete="new-password"
        value={formData.confirm_password}
        onChange={(event) =>
          updateFieldMB(
            "confirm_password",
            event.target.value,
          )
        }
        minLength={8}
        maxLength={128}
        required
      />

      <button
        type="submit"
        disabled={isSubmitting}
      >
        {isSubmitting
          ? "Creating account..."
          : "Create account"}
      </button>

      <p className="pt-2 text-center text-sm text-text-secondary">
        Already have an account?{" "}
        <Link
          to="/login"
          className="font-semibold text-brand-secondary hover:text-brand-primary-hover"
        >
          Sign in
        </Link>
      </p>
    </form>
  );
}