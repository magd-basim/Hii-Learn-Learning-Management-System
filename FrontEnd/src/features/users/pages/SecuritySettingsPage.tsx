import {
  useCallback,
  useEffect,
  useState,
  type FormEvent,
} from "react";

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

import GoogleLoginButtonMB from "../../auth/components/GoogleLoginButton";

import {
  handleApiErrorMB,
} from "../../../lib/axios";


type TwoFactorSetupInformationMB = {
  secret?: string;
  provisioning_uri?: string;
  qr_code?: string;
  message?: string;
};


export default function SecuritySettingsPageMB() {
  const [twoFactor, setTwoFactor] =
    useState<TwoFactorStatusMB | null>(null);

  const [accounts, setAccounts] =
    useState<ExternalAccountMB[]>([]);

  const [code, setCode] = useState("");

  const [recoveryCodes, setRecoveryCodes] =
    useState<string[]>([]);

  const [setupInformation, setSetupInformation] =
    useState<TwoFactorSetupInformationMB | null>(null);

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const [isLoading, setIsLoading] = useState(true);

  const [isSubmitting, setIsSubmitting] =
    useState(false);


  const loadSecurityDataMB = useCallback(
    async () => {
      setIsLoading(true);
      setError("");

      try {
        const [
          status,
          externalAccounts,
        ] = await Promise.all([
          getTwoFactorStatusMB(),
          getExternalAccountsMB(),
        ]);

        setTwoFactor(status);
        setAccounts(externalAccounts);
      } catch (requestError) {
        setError(
          handleApiErrorMB(requestError),
        );
      } finally {
        setIsLoading(false);
      }
    },
    [],
  );


  const refreshExternalAccountsMB = useCallback(
    async () => {
      const externalAccounts =
        await getExternalAccountsMB();

      setAccounts(externalAccounts);
    },
    [],
  );


  useEffect(() => {
    void loadSecurityDataMB();
  }, [loadSecurityDataMB]);


  async function runSecurityActionMB(
    action: () => Promise<unknown>,
    successMessage: string,
  ): Promise<boolean> {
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
        const recoveryCodesResult = (
          result as {
            recovery_codes?: unknown;
          }
        ).recovery_codes;

        if (Array.isArray(recoveryCodesResult)) {
          setRecoveryCodes(
            recoveryCodesResult.filter(
              (item): item is string =>
                typeof item === "string",
            ),
          );
        }

        setSetupInformation(null);
      } else if (
        result &&
        typeof result === "object"
      ) {
        setSetupInformation(
          result as TwoFactorSetupInformationMB,
        );
      } else {
        setSetupInformation(null);
      }

      setMessage(successMessage);

      await loadSecurityDataMB();

      return true;
    } catch (requestError) {
      setError(
        handleApiErrorMB(requestError),
      );

      return false;
    } finally {
      setIsSubmitting(false);
    }
  }


  async function handleEnableTwoFactorMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!code.trim()) {
      setError("Enter the verification code.");
      return;
    }

    const succeeded = await runSecurityActionMB(
      () => enableTwoFactorMB(code.trim()),
      "Two-factor authentication enabled.",
    );

    if (succeeded) {
      setCode("");
      setSetupInformation(null);
    }
  }


  async function handleDisableTwoFactorMB(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (!code.trim()) {
      setError("Enter the verification code.");
      return;
    }

    const succeeded = await runSecurityActionMB(
      () => disableTwoFactorMB(code.trim()),
      "Two-factor authentication disabled.",
    );

    if (succeeded) {
      setCode("");
      setRecoveryCodes([]);
      setSetupInformation(null);
    }
  }


  async function handleUnlinkAccountMB(
    accountId: number,
  ) {
    if (
      !window.confirm(
        "Unlink this external account?",
      )
    ) {
      return;
    }

    await runSecurityActionMB(
      () => unlinkExternalAccountMB(accountId),
      "External account unlinked.",
    );
  }


  const isGoogleLinkedMB = accounts.some(
    (account) =>
      account.provider.toLowerCase() === "google",
  );


  if (isLoading) {
    return (
      <div className="page-loading">
        Loading security settings...
      </div>
    );
  }


  return (
    <section className="security-settings-page space-y-6">
      <header>
        <h1 className="text-2xl font-extrabold text-text-primary">
          Security settings
        </h1>

        <p className="mt-2 text-sm text-text-secondary">
          Manage your sign-in methods and account protection.
        </p>
      </header>


      {error && (
        <p
          className="form-error rounded-lg border border-danger/20 bg-danger-bg/30 p-3 text-sm"
          role="alert"
        >
          {error}
        </p>
      )}

      {message && (
        <p
          className="form-success rounded-lg border border-success/20 bg-success-bg/30 p-3 text-sm"
          role="status"
        >
          {message}
        </p>
      )}


      {/* Two-factor authentication */}

      <section className="settings-section space-y-5">
        <div>
          <h2 className="text-lg font-bold text-text-primary">
            Two-factor authentication
          </h2>

          <p className="mt-1 text-sm text-text-secondary">
            Add an extra verification step when signing in.
          </p>
        </div>


        <div className="rounded-xl border border-border bg-surface-elevated p-4">
          <p className="text-sm text-text-secondary">
            Current status
          </p>

          <div className="mt-2 flex flex-wrap items-center gap-3">
            <span
              className={[
                "inline-flex rounded-full border px-3 py-1 text-xs font-semibold",
                twoFactor?.is_enabled
                  ? "border-success/30 bg-success-bg text-success"
                  : "border-warning/30 bg-warning-bg text-warning",
              ].join(" ")}
            >
              {twoFactor?.is_enabled
                ? "Enabled"
                : "Disabled"}
            </span>

            <span className="text-sm text-text-secondary">
              Method:{" "}
              {twoFactor?.method === "totp"
                ? "Authenticator app"
                : twoFactor?.method === "email"
                  ? "Email verification"
                  : "Not configured"}
            </span>
          </div>
        </div>


        {/* Initial setup */}

        {!twoFactor?.is_enabled && (
          <div className="space-y-3">
            <h3 className="font-semibold text-text-primary">
              Choose a verification method
            </h3>

            <div className="grid gap-3 sm:grid-cols-2">
              <article className="rounded-xl border border-border bg-surface p-4">
                <h4 className="font-semibold text-text-primary">
                  Authenticator app
                </h4>

                <p className="mt-2 text-sm text-text-secondary">
                  Use a compatible authenticator app to generate verification codes.
                </p>

                <button
                  type="button"
                  disabled={isSubmitting}
                  className="mt-4 w-full"
                  onClick={() =>
                    void runSecurityActionMB(
                      setupTotpMB,
                      "Authenticator app setup information generated.",
                    )
                  }
                >
                  Set up authenticator app
                </button>
              </article>

              <article className="rounded-xl border border-border bg-surface p-4">
                <h4 className="font-semibold text-text-primary">
                  Email verification
                </h4>

                <p className="mt-2 text-sm text-text-secondary">
                  Receive a verification code through your registered email address.
                </p>

                <button
                  type="button"
                  disabled={isSubmitting}
                  className="mt-4 w-full"
                  onClick={() =>
                    void runSecurityActionMB(
                      setupEmailTwoFactorMB,
                      "Email two-factor setup started. Check your inbox for the verification code.",
                    )
                  }
                >
                  Set up email verification
                </button>
              </article>
            </div>
          </div>
        )}


        {/* TOTP setup information */}

        {setupInformation?.qr_code && (
          <section className="rounded-xl border border-border bg-surface p-5">
            <h3 className="font-semibold text-text-primary">
              Configure your authenticator app
            </h3>

            <p className="mt-2 text-sm text-text-secondary">
              Scan this QR code using your authenticator app.
              Then enter the generated code below to enable two-factor authentication.
            </p>

            <div className="mt-4 flex flex-col items-center gap-4">
              <div className="rounded-xl bg-white p-3">
                <img
                  src={setupInformation.qr_code}
                  alt="Authenticator app setup QR code"
                  className="size-48 object-contain"
                />
              </div>

              {setupInformation.secret && (
                <div className="w-full max-w-lg">
                  <p className="text-xs font-semibold text-text-muted">
                    Manual setup key
                  </p>

                  <code className="mt-2 block break-all rounded-lg border border-border bg-background p-3 text-sm text-brand-secondary">
                    {setupInformation.secret}
                  </code>
                </div>
              )}

              {setupInformation.provisioning_uri && (
                <details className="w-full max-w-lg">
                  <summary className="cursor-pointer text-sm font-semibold text-brand-secondary">
                    View provisioning URI
                  </summary>

                  <code className="mt-2 block break-all rounded-lg border border-border bg-background p-3 text-xs text-text-secondary">
                    {setupInformation.provisioning_uri}
                  </code>
                </details>
              )}
            </div>

            <p className="mt-4 text-xs text-warning">
              Keep your setup key private. Anyone who obtains it may be able to generate your verification codes.
            </p>
          </section>
        )}


        {/* Email setup information */}

        {setupInformation?.message && (
          <p className="rounded-lg border border-info/20 bg-info-bg/30 p-3 text-sm text-text-secondary">
            {setupInformation.message}
          </p>
        )}


        {/* Enable two-factor authentication */}

        {!twoFactor?.is_enabled &&
          Boolean(twoFactor?.method) && (
            <form
              onSubmit={handleEnableTwoFactorMB}
              className="grid gap-3 rounded-xl border border-border bg-surface p-4"
            >
              <div>
                <h3 className="font-semibold text-text-primary">
                  Confirm setup
                </h3>

                <p className="mt-1 text-sm text-text-secondary">
                  Enter the verification code to activate two-factor authentication.
                </p>
              </div>

              <label htmlFor="enable-two-factor-code">
                Verification code
              </label>

              <input
                id="enable-two-factor-code"
                value={code}
                onChange={(event) =>
                  setCode(event.target.value)
                }
                maxLength={128}
                autoComplete="one-time-code"
                required
              />

              <button
                type="submit"
                disabled={isSubmitting || !code.trim()}
              >
                {isSubmitting
                  ? "Enabling..."
                  : "Enable two-factor authentication"}
              </button>
            </form>
          )}


        {/* Disable two-factor authentication */}

        {twoFactor?.is_enabled && (
          <form
            onSubmit={handleDisableTwoFactorMB}
            className="grid gap-3 rounded-xl border border-border bg-surface p-4"
          >
            <div>
              <h3 className="font-semibold text-text-primary">
                Disable two-factor authentication
              </h3>

              <p className="mt-1 text-sm text-text-secondary">
                Confirm your identity before disabling this security feature.
              </p>
            </div>

            {twoFactor.method === "email" && (
              <button
                type="button"
                className="button-secondary"
                disabled={isSubmitting}
                onClick={() =>
                  void runSecurityActionMB(
                    requestDisableTwoFactorCodeMB,
                    "A verification code was sent to your email.",
                  )
                }
              >
                Request disable verification code
              </button>
            )}

            <label htmlFor="disable-two-factor-code">
              {twoFactor.method === "totp"
                ? "Authenticator code"
                : "Email verification code"}
            </label>

            <input
              id="disable-two-factor-code"
              value={code}
              onChange={(event) =>
                setCode(event.target.value)
              }
              maxLength={128}
              autoComplete="one-time-code"
              required
            />

            <button
              type="submit"
              disabled={isSubmitting || !code.trim()}
            >
              {isSubmitting
                ? "Disabling..."
                : "Disable two-factor authentication"}
            </button>
          </form>
        )}


        {/* Recovery codes */}

        {twoFactor?.is_enabled && (
          <div className="rounded-xl border border-border bg-surface p-4">
            <h3 className="font-semibold text-text-primary">
              Recovery codes
            </h3>

            <p className="mt-1 text-sm text-text-secondary">
              Generate a new set of recovery codes if you need to replace your existing set.
            </p>

            <button
              type="button"
              className="mt-4"
              disabled={isSubmitting}
              onClick={() =>
                void runSecurityActionMB(
                  regenerateRecoveryCodesMB,
                  "New recovery codes generated. Save them securely.",
                )
              }
            >
              Regenerate recovery codes
            </button>
          </div>
        )}


        {recoveryCodes.length > 0 && (
          <section className="rounded-xl border border-warning/30 bg-warning-bg/20 p-4">
            <h3 className="font-semibold text-text-primary">
              Save your recovery codes
            </h3>

            <p className="mt-2 text-sm text-text-secondary">
              Store these codes securely. They are displayed after generation and should not be shared.
            </p>

            <ul className="mt-4 grid gap-2 sm:grid-cols-2">
              {recoveryCodes.map((item, index) => (
                <li
                  key={`${index}-${item}`}
                  className="rounded-lg border border-border bg-background px-3 py-2"
                >
                  <code className="break-all text-sm text-brand-secondary">
                    {item}
                  </code>
                </li>
              ))}
            </ul>
          </section>
        )}
      </section>


      {/* Linked external accounts */}

      <section className="settings-section space-y-4">
        <div>
          <h2 className="text-lg font-bold text-text-primary">
            Linked external accounts
          </h2>

          <p className="mt-1 text-sm text-text-secondary">
            Review and manage the external accounts connected to your profile.
          </p>
        </div>


        {/* Google account linking */}

        <div className="rounded-xl border border-border bg-surface p-4">
          <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
            <div className="min-w-0">
              <h3 className="font-semibold text-text-primary">
                Google account
              </h3>

              <p className="mt-1 text-sm text-text-secondary">
                Connect your Google account as an additional sign-in method.
              </p>
            </div>

            {isGoogleLinkedMB ? (
              <span className="inline-flex w-fit items-center rounded-full border border-success/30 bg-success-bg px-3 py-2 text-xs font-semibold text-success">
                Google connected
              </span>
            ) : (
              <div className="w-full sm:w-auto sm:min-w-56">
                <GoogleLoginButtonMB
                  mode="link"
                  onLinkedMB={refreshExternalAccountsMB}
                />
              </div>
            )}
          </div>
        </div>


        {accounts.length === 0 ? (
          <div className="rounded-xl border border-dashed border-border-strong p-5 text-center">
            <p className="text-sm text-text-secondary">
              No external accounts are currently linked.
            </p>
          </div>
        ) : (
          <div className="grid gap-3">
            {accounts.map((account) => (
              <article
                key={account.id}
                className="flex flex-col justify-between gap-4 rounded-xl border border-border bg-surface p-4 sm:flex-row sm:items-center"
              >
                <div className="min-w-0">
                  <p className="font-semibold text-text-primary">
                    {account.provider}
                  </p>

                  <p className="mt-1 break-all text-sm text-text-secondary">
                    {account.provider_email}
                  </p>
                </div>

                <button
                  type="button"
                  className="button-secondary"
                  disabled={isSubmitting}
                  onClick={() =>
                    void handleUnlinkAccountMB(
                      account.id,
                    )
                  }
                >
                  Unlink account
                </button>
              </article>
            ))}
          </div>
        )}
      </section>
    </section>
  );
}