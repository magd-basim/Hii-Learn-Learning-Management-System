import { useCallback, useEffect, useState } from "react";

import {
  getUserSessionsMB,
  revokeOtherSessionsMB,
  revokeUserSessionMB,
} from "../api/userApi";

import type { SessionMB } from "../../auth/types/authTypes";

import AccountPageLayoutMB from "../components/AccountPageLayout";

import ButtonMB from "../../../components/common/Button";
import CardMB from "../../../components/common/Card";
import PageHeaderMB from "../../../components/common/PageHeader";

import EmptyStateMB from "../../../components/feedback/EmptyState";
import ErrorStateMB from "../../../components/feedback/ErrorState";
import LoadingSpinnerMB from "../../../components/feedback/LoadingSpinner";

import { handleApiErrorMB } from "../../../lib/axios";

function formatDateTimeMB(value: string | null): string {
  if (!value) {
    return "Unavailable";
  }

  const dateMB = new Date(value);

  if (Number.isNaN(dateMB.getTime())) {
    return "Unavailable";
  }

  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(dateMB);
}

export default function SessionsPageMB() {
  const [sessions, setSessions] = useState<SessionMB[]>([]);

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const loadSessionsMB = useCallback(async () => {
    setIsLoading(true);
    setError("");

    try {
      const responseMB = await getUserSessionsMB();
      setSessions(responseMB);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadSessionsMB();
  }, [loadSessionsMB]);

  async function handleRevokeMB(sessionKey: string) {
    const confirmedMB = window.confirm(
      "Revoke this session? The device using it may need to sign in again.",
    );

    if (!confirmedMB) {
      return;
    }

    setIsSubmitting(true);
    setError("");
    setMessage("");

    try {
      await revokeUserSessionMB(sessionKey);
      setMessage("The selected session was revoked.");
      await loadSessionsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleRevokeOthersMB() {
    const confirmedMB = window.confirm(
      "Revoke all other active sessions?",
    );

    if (!confirmedMB) {
      return;
    }

    setIsSubmitting(true);
    setError("");
    setMessage("");

    try {
      const responseMB = await revokeOtherSessionsMB();

      setMessage(
        responseMB.message || "Other sessions were revoked.",
      );

      await loadSessionsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <AccountPageLayoutMB>
      <PageHeaderMB
        title="Active sessions"
        description="Review the sessions associated with your account and revoke sessions you no longer recognize."
        actions={
          <ButtonMB
            type="button"
            variant="danger"
            disabled={isLoading || isSubmitting || sessions.length === 0}
            isLoading={isSubmitting}
            onClick={() => void handleRevokeOthersMB()}
          >
            Revoke other sessions
          </ButtonMB>
        }
      />

      {error && !isLoading && sessions.length > 0 && (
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

      {isLoading ? (
        <CardMB className="flex min-h-40 items-center justify-center">
          <LoadingSpinnerMB label="Loading active sessions..." />
        </CardMB>
      ) : error && sessions.length === 0 ? (
        <ErrorStateMB
          message={error}
          onRetry={() => void loadSessionsMB()}
        />
      ) : sessions.length === 0 ? (
        <EmptyStateMB
          title="No active sessions"
          description="The server did not return any active sessions for your account."
        />
      ) : (
        <div className="grid min-w-0 gap-4">
          {sessions.map((sessionMB) => (
            <CardMB
              key={sessionMB.session_key}
              className="space-y-4"
            >
              <div className="flex min-w-0 flex-wrap items-start justify-between gap-3">
                <div className="min-w-0">
                  <h2 className="break-words font-bold text-text-primary">
                    {sessionMB.device_name || "Unknown device"}
                  </h2>

                  <p className="mt-1 text-sm text-text-secondary">
                    {sessionMB.device_type || "Device type unavailable"}
                  </p>
                </div>

                <ButtonMB
                  type="button"
                  size="small"
                  variant="danger"
                  disabled={isSubmitting}
                  onClick={() =>
                    void handleRevokeMB(sessionMB.session_key)
                  }
                >
                  Revoke session
                </ButtonMB>
              </div>

              <dl className="grid min-w-0 gap-x-6 gap-y-4 text-sm sm:grid-cols-2">
                <div className="min-w-0">
                  <dt className="text-xs font-semibold uppercase tracking-wide text-text-muted">
                    IP address
                  </dt>

                  <dd className="mt-1 break-all text-text-primary">
                    {sessionMB.ip_address || "Unavailable"}
                  </dd>
                </div>

                <div className="min-w-0">
                  <dt className="text-xs font-semibold uppercase tracking-wide text-text-muted">
                    Last activity
                  </dt>

                  <dd className="mt-1 text-text-primary">
                    {formatDateTimeMB(sessionMB.last_activity_at)}
                  </dd>
                </div>

                <div className="min-w-0">
                  <dt className="text-xs font-semibold uppercase tracking-wide text-text-muted">
                    Created
                  </dt>

                  <dd className="mt-1 text-text-primary">
                    {formatDateTimeMB(sessionMB.created_at)}
                  </dd>
                </div>

                <div className="min-w-0">
                  <dt className="text-xs font-semibold uppercase tracking-wide text-text-muted">
                    Expires
                  </dt>

                  <dd className="mt-1 text-text-primary">
                    {formatDateTimeMB(sessionMB.expires_at)}
                  </dd>
                </div>
              </dl>

              {sessionMB.user_agent && (
                <details className="border-t border-border-subtle pt-3">
                  <summary className="cursor-pointer text-sm font-semibold text-brand-secondary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-primary">
                    Device details
                  </summary>

                  <p className="mt-3 break-all text-xs leading-6 text-text-muted">
                    {sessionMB.user_agent}
                  </p>
                </details>
              )}
            </CardMB>
          ))}
        </div>
      )}
    </AccountPageLayoutMB>
  );
}