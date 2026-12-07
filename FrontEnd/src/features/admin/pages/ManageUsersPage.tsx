import { useState, type FormEvent } from "react";
import apiClientMB from "../../../lib/axios";
import type { UserMB } from "../../auth/types/authTypes";
import { handleApiErrorMB } from "../../../lib/axios";

export default function ManageUsersPageMB() {
  const [userId, setUserId] = useState("");
  const [user, setUser] = useState<UserMB | null>(null);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  async function handleSearchMB(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setUser(null);
    setError("");
    setIsLoading(true);

    try {
      const response = await apiClientMB.get<UserMB>(
        `/users/${Number(userId)}`,
      );

      setUser(response.data);
    } catch (requestError) {
      setError(handleApiErrorMB(requestError));
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <section className="page-section">
      <h1>Manage Users</h1>

      <form onSubmit={handleSearchMB} className="data-form">
        <label htmlFor="user-id">User ID</label>
        <input
          id="user-id"
          type="number"
          min="1"
          value={userId}
          onChange={(event) => setUserId(event.target.value)}
          required
        />

        <button type="submit" disabled={isLoading}>
          {isLoading ? "Searching..." : "Find user"}
        </button>
      </form>

      {error && <p className="form-error">{error}</p>}

      {user && (
        <article className="data-card">
          <h2>{user.first_name} {user.last_name}</h2>
          <p>ID: {user.id}</p>
          <p>Username: {user.username}</p>
          <p>Email: {user.email}</p>
          <p>Status: {user.is_active ? "Active" : "Inactive"}</p>
          <p>Verified: {user.is_verified ? "Yes" : "No"}</p>
        </article>
      )}

      <p className="implementation-note">
        User listing, searching, filtering, activation, and deactivation
        require additional backend endpoints.
      </p>
    </section>
  );
}
