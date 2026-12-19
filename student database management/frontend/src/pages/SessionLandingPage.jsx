import { Navigate } from "react-router-dom";

export default function SessionLandingPage({ user }) {
  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return (
    <main className="landing-page">
      <section className="landing-card">
        <p className="login-card__eyebrow">SIGNED IN</p>
        <h1>Welcome, {user.name}</h1>
        <p>
          Your {user.role} account is connected. More features will be added in
          the next milestones.
        </p>
      </section>
    </main>
  );
}
