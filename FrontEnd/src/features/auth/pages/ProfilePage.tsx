
import { useAuthMB } from "../../auth/context/AuthContext";

export default function ProfilePageMB() {
  const { user } = useAuthMB();

  if (!user) {
    return <p>Profile information is unavailable.</p>;
  }

  return (
    <section>
      <h1>My Profile</h1>

      <dl className="details-list">
        <dt>Username</dt>
        <dd>{user.username}</dd>

        <dt>Email</dt>
        <dd>{user.email}</dd>

        <dt>First name</dt>
        <dd>{user.first_name}</dd>

        <dt>Last name</dt>
        <dd>{user.last_name}</dd>

        <dt>Account status</dt>
        <dd>{user.is_active ? "Active" : "Inactive"}</dd>

        <dt>Email verification</dt>
        <dd>{user.is_verified ? "Verified" : "Not verified"}</dd>
      </dl>
    </section>
  );
}
