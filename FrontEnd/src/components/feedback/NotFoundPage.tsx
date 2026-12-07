import { Link } from "react-router-dom";

export default function NotFoundPageMB() {
  return (
    <main className="message-page">
      <h1>Page not found</h1>
      <p>The requested page does not exist.</p>
      <Link to="/">Return to home</Link>
    </main>
  );
}
