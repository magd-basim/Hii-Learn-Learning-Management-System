import { Link } from "react-router-dom";

export default function UnauthorizedPageMB() {
  return (
    <main className="message-page">
      <h1>Access denied</h1>
      <p>
        You do not have permission to access this page.
      </p>
      <Link to="/">Return to home</Link>
    </main>
  );
}
