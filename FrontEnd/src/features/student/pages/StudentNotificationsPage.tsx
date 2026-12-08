import { useEffect, useState } from "react";

import {
  deleteNotificationMB,
  getMyNotificationsMB,
  markAllNotificationsAsReadMB,
  markNotificationAsReadMB,
} from "../api/studentApi";

import type {
  NotificationMB,
  PaginatedResponseMB,
} from "../types/studentTypes";

import { handleApiErrorMB } from "../../../lib/axios";

export default function StudentNotificationsPageMB() {
  const [result, setResult] =
    useState<PaginatedResponseMB<NotificationMB> | null>(null);

  const [page, setPage] = useState(1);
  const [unreadOnly, setUnreadOnly] = useState(false);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  async function loadNotificationsMB() {
    setIsLoading(true);
    setError("");

    try {
      const response = await getMyNotificationsMB(
        page,
        20,
        unreadOnly,
      );

      setResult(response);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadNotificationsMB();
  }, [page, unreadOnly]);

  async function handleMarkAsReadMB(
    notificationId: number,
  ) {
    try {
      await markNotificationAsReadMB(notificationId);
      await loadNotificationsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    }
  }

  async function handleMarkAllAsReadMB() {
    try {
      await markAllNotificationsAsReadMB();
      await loadNotificationsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    }
  }

  async function handleDeleteNotificationMB(
    notificationId: number,
  ) {
    try {
      await deleteNotificationMB(notificationId);
      await loadNotificationsMB();
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    }
  }

  return (
    <section className="page-section">
      <header className="page-header">
        <h1>Notifications</h1>

        <button
          type="button"
          onClick={handleMarkAllAsReadMB}
        >
          Mark all as read
        </button>
      </header>

      <label>
        <input
          type="checkbox"
          checked={unreadOnly}
          onChange={(event) => {
            setPage(1);
            setUnreadOnly(event.target.checked);
          }}
        />
        Show unread only
      </label>

      {error && (
        <p className="form-error">{error}</p>
      )}

      {isLoading ? (
        <p>Loading notifications...</p>
      ) : !result || result.items.length === 0 ? (
        <p>No notifications found.</p>
      ) : (
        <>
          <div className="data-list">
            {result.items.map((notification) => (
              <article
                className="data-card"
                key={notification.id}
              >
                <h2>{notification.title}</h2>

                <p>{notification.message}</p>

                <p>
                  Type: {notification.notification_type}
                </p>

                <p>
                  Received:{" "}
                  {new Date(
                    notification.created_at,
                  ).toLocaleString()}
                </p>

                <p>
                  Status:{" "}
                  {notification.is_read ? "Read" : "Unread"}
                </p>

                <div className="form-actions">
                  {!notification.is_read && (
                    <button
                      type="button"
                      onClick={() =>
                        void handleMarkAsReadMB(
                          notification.id,
                        )
                      }
                    >
                      Mark as read
                    </button>
                  )}

                  <button
                    type="button"
                    onClick={() =>
                      void handleDeleteNotificationMB(
                        notification.id,
                      )
                    }
                  >
                    Delete
                  </button>
                </div>
              </article>
            ))}
          </div>

          <div className="pagination">
            <button
              type="button"
              disabled={page <= 1}
              onClick={() => setPage((current) => current - 1)}
            >
              Previous
            </button>

            <span>
              Page {result.page} of {result.pages}
            </span>

            <button
              type="button"
              disabled={page >= result.pages}
              onClick={() => setPage((current) => current + 1)}
            >
              Next
            </button>
          </div>
        </>
      )}
    </section>
  );
}
