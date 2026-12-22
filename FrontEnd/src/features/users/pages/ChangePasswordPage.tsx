import { useState, type FormEvent } from "react";

import { changePasswordMB } from "../api/authApi";
import AccountPageLayoutMB from "../components/AccountPageLayout";

import ButtonMB from "../../../components/common/Button";
import CardMB from "../../../components/common/Card";
import InputMB from "../../../components/common/Input";
import PageHeaderMB from "../../../components/common/PageHeader";

import { handleApiErrorMB } from "../../../lib/axios";

export default function ChangePasswordPageMB() {
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmation, setConfirmation] = useState("");

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmitMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    setError("");
    setMessage("");

    if (newPassword !== confirmation) {
      setError("Password confirmation does not match.");
      return;
    }

    if (newPassword === currentPassword) {
      setError(
        "The new password must be different from the current password.",
      );
      return;
    }

    setIsSubmitting(true);

    try {
      const resultMB = await changePasswordMB(
        currentPassword,
        newPassword,
      );

      setMessage(resultMB.message || "Password changed successfully.");

      setCurrentPassword("");
      setNewPassword("");
      setConfirmation("");
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <AccountPageLayoutMB>
      <PageHeaderMB
        title="Change password"
        description="Choose a new password to protect your account."
      />

      {error && (
        <div
          className="rounded-xl border border-danger/30 bg-danger-bg/40 p-4 text-sm text-danger"
          role="alert"
        >
          {error}
        </div>
      )}

      {message && (
        <div
          className="rounded-xl border border-success/30 bg-success-bg/30 p-4 text-sm text-success"
          role="status"
        >
          {message}
        </div>
      )}

      <CardMB className="max-w-2xl">
        <form onSubmit={handleSubmitMB} className="space-y-5">
          <InputMB
            label="Current password"
            name="current_password"
            type="password"
            value={currentPassword}
            onChange={(event) =>
              setCurrentPassword(event.currentTarget.value)
            }
            autoComplete="current-password"
            required
          />

          <InputMB
            label="New password"
            name="new_password"
            type="password"
            value={newPassword}
            onChange={(event) =>
              setNewPassword(event.currentTarget.value)
            }
            minLength={8}
            maxLength={128}
            autoComplete="new-password"
            helperText="Use at least 8 characters."
            required
          />

          <InputMB
            label="Confirm new password"
            name="confirm_password"
            type="password"
            value={confirmation}
            onChange={(event) =>
              setConfirmation(event.currentTarget.value)
            }
            minLength={8}
            maxLength={128}
            autoComplete="new-password"
            required
          />

          <div className="flex justify-end border-t border-border-subtle pt-5">
            <ButtonMB
              type="submit"
              isLoading={isSubmitting}
              loadingText="Updating password..."
            >
              Change password
            </ButtonMB>
          </div>
        </form>
      </CardMB>
    </AccountPageLayoutMB>
  );
}