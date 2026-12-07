
import { useEffect, useState } from "react";
import {
  disableTwoFactorMB,
  enableTwoFactorMB,
  getExternalAccountsMB,
  getTwoFactorStatusMB,
  regenerateRecoveryCodesMB,
  requestDisableTwoFactorCodeMB,
  setupEmailTwoFactorMB,
  setupTotpMB,
  unlinkExternalAccountMB,
  type ExternalAccountMB,
  type TwoFactorStatusMB,
} from "../api/userApi";
import { handleApiErrorMB } from "../../../lib/axios";

export default function SecuritySettingsPageMB() {
  const [twoFactor, setTwoFactor] =
    useState<TwoFactorStatusMB | null>(null);

  const [accounts, setAccounts] = useState<ExternalAccountMB[]>([]);
  const [code, setCode] = useState("");
  const [recoveryCodes, setRecoveryCodes] = useState<string[]>([]);
  const [setupInformation, setSetupInformation] = useState<unknown>(null);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function loadSecurityDataMB() {
    setIsLoading(true);
    setError("");

    try {
      const [status, externalAccounts] = await Promise.all([
        getTwoFactorStatusMB(),
        getExternalAccountsMB(),
      ]);

      setTwoFactor(status);
      setAccounts(externalAccounts);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadSecurityDataMB();
  }, []);

  async function runSecurityActionMB(
    action: () => Promise<unknown>,
    successMessage: string,
  ) {
    setError("");
    setMessage("");
    setIsSubmitting(true);

    try {
      const result = await action();

      if (
        result &&
        typeof result === "object" &&
        "recovery_codes" in result
      ) {
        const codes = (result as {
          recovery_codes: string[];
        }).recovery_codes;

        setRecoveryCodes(codes);
      } else {
        setSetupInformation(result);
      }

      setMessage(successMessage);
      await loadSecurityDataMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleUnlinkAccountMB(accountId: number) {
    if (!window.confirm("Unlink this external account?")) return;

    await runSecurityActionMB(
      () => unlinkExternalAccountMB(accountId),
      "External account unlinked.",
    );
  }

  if (isLoading) return <p>Loading security settings...</p>;

  return (
    <section>
      <h1>Security Settings</h1>

      {error && <p className="form-error">{error}</p>}
      {message && <p className="form-success">{message}</p>}

      <section className="settings-section">
        <h2>Two-factor authentication</h2>

        <p>
          Status: {twoFactor?.is_enabled ? "Enabled" : "Disabled"}
        </p>

        <p>Method: {twoFactor?.method ?? "Not configured"}</p>

        <button
          type="button"
          disabled={isSubmitting}
          onClick={() =>
            void runSecurityActionMB(
              setupTotpMB,
              "TOTP setup information generated.",
            )
          }
        >
          Set up authenticator app
        </button>

        <button
          type="button"
          disabled={isSubmitting}
          onClick={() =>
            void runSecurityActionMB(
              setupEmailTwoFactorMB,
              "Email two-factor setup started.",
            )
          }
        >
          Set up email verification
        </button>

        <label>Verification code</label>
        <input
          value={code}
          onChange={(event) => setCode(event.target.value)}
          maxLength={128}
        />

        <button
          type="button"
          disabled={isSubmitting || !code}
          onClick={() =>
            void runSecurityActionMB(
              () => enableTwoFactorMB(code),
              "Two-factor authentication enabled.",
            )
          }
        >
          Enable two-factor authentication
        </button>

        <button
          type="button"
          disabled={isSubmitting}
          onClick={() =>
            void runSecurityActionMB(
              requestDisableTwoFactorCodeMB,
              "Disable verification code requested.",
            )
          }
        >
          Request disable code
        </button>

        <button
          type="button"
          disabled={isSubmitting || !code}
          onClick={() =>
            void runSecurityActionMB(
              () => disableTwoFactorMB(code),
              "Two-factor authentication disabled.",
            )
          }
        >
          Disable two-factor authentication
        </button>

        <button
          type="button"
          disabled={isSubmitting}
          onClick={() =>
            void runSecurityActionMB(
              regenerateRecoveryCodesMB,
              "New recovery codes generated.",
            )
          }
        >
          Regenerate recovery codes
        </button>

        {setupInformation !== null && (
          <pre className="setup-information">
            {JSON.stringify(setupInformation, null, 2)}
          </pre>
        )}

        {recoveryCodes.length > 0 && (
          <div>
            <h3>Save your recovery codes</h3>
            <ul>
              {recoveryCodes.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        )}
      </section>

      <section className="settings-section">
        <h2>Linked external accounts</h2>

        {accounts.length === 0 ? (
          <p>No linked external accounts.</p>
        ) : (
          accounts.map((account) => (
            <article key={account.id} className="data-card">
              <p>Provider: {account.provider}</p>
              <p>Email: {account.provider_email}</p>
              <button
                type="button"
                disabled={isSubmitting}
                onClick={() =>
                  void handleUnlinkAccountMB(account.id)
                }
              >
                Unlink account
              </button>
            </article>
          ))
        )}
      </section>
    </section>
  );
}
