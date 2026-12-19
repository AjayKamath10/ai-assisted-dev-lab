import { Link } from "react-router-dom";

export default function NotFoundPage() {
  return (
    <main className="page-shell">
      <h1>Page not found</h1>
      <p>The page you requested does not exist.</p>
      <Link to="/">Go to your home page</Link>
    </main>
  );
}
