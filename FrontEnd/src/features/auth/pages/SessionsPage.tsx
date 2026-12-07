
import { useEffect, useState } from "react";
import {
  getUserSessionsMB,
  revokeOtherSessionsMB,
  revokeUserSessionMB,
} from "../api/userApi";
import type { SessionMB } from "../../auth/types/authTypes";
import { handleApiErrorMB } from "../../../lib/axios";

export default function SessionsPageMB() {
  const [sessions, setSessions] = useState<SessionMB[]>([]);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function loadSessionsMB() {
    setIsLoading(true);
    setError("");

    try {
      setSessions(await getUserSessionsMB());
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadSessionsMB();
  }, []);

  async function handleRevokeMB(sessionKey: string) {
    if (!window.confirm("Revoke this session?")) return;

    setIsSubmitting(true);
    setError("");
    setMessage("");

    try {
      await revokeUserSessionMB(sessionKey);
      setMessage("Session revoked.");
      await loadSessionsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleRevokeOthersMB() {
    if (!window.confirm("Revoke all other sessions?")) return;

    setIsSubmitting(true);
    setError("");
    setMessage("");

    try {
      const result = await revokeOtherSessionsMB();
      setMessage(result.message);
      await loadSessionsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsSubmitting(false);
    }
  }

  if (isLoading) return <p>Loading sessions...</p>;

  return (
    <section>
      <h1>Active Sessions</h1>

      {error && <p className="form-error">{error}</p>}
      {message && <p className="form-success">{message}</p>}

      <button
        type="button"
        onClick={handleRevokeOthersMB}
        disabled={isSubmitting}
      >
        Revoke other sessions
      </button>

      {sessions.length === 0 ? (
        <p>No sessions were returned.</p>
      ) : (
        <div className="data-list">
          {sessions.map((session) => (
            <article key={session.session_key} className="data-card">
              <h2>{session.device_name ?? "Unknown device"}</h2>
              <p>Device type: {session.device_type ?? "Unknown"}</p>
              <p>IP address: {session.ip_address ?? "Unavailable"}</p>
              <p>Last activity: {new Date(
                session.last_activity_at,
              ).toLocaleString()}</p>
              <p>Expires: {new Date(
                session.expires_at,
              ).toLocaleString()}</p>

              <button
                type="button"
                onClick={() =>
                  handleRevokeMB(session.session_key)
                }
                disabled={isSubmitting}
              >
                Revoke session
              </button>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
