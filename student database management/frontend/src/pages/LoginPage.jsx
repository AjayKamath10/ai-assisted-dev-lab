import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { login } from "../api/auth.js";

export default function LoginPage({ onLogin }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const navigate = useNavigate();

  async function handleSubmit(event) {
    event.preventDefault();
    setErrors({});
    setFormError("");
    setIsSubmitting(true);

    try {
      const session = await login({ email, password });
      onLogin(session);
      navigate(session.user.role === "admin" ? "/dashboard" : "/me", {
        replace: true,
      });
    } catch (error) {
      const responseError = error.response?.data?.error;
      if (responseError?.code === "VALIDATION_ERROR") {
        setErrors(responseError.details || {});
      } else {
        setFormError(
          responseError?.message ||
            "Could not reach the server. Please try again.",
        );
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="login-page">
      <section className="login-card" aria-labelledby="login-title">
        <p className="login-card__eyebrow">STUDENT MANAGEMENT SYSTEM</p>
        <h1 id="login-title">Welcome back</h1>
        <p className="login-card__intro">Sign in to continue to your account.</p>

        <form className="login-form" onSubmit={handleSubmit}>
          <div className="form-field">
            <label htmlFor="email">Email</label>
            <input
              autoComplete="email"
              id="email"
              name="email"
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              aria-invalid={Boolean(errors.email)}
              aria-describedby={errors.email ? "email-error" : undefined}
              required
            />
            {errors.email && (
              <p className="field-error" id="email-error">
                {errors.email}
              </p>
            )}
          </div>

          <div className="form-field">
            <label htmlFor="password">Password</label>
            <input
              autoComplete="current-password"
              id="password"
              name="password"
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              aria-invalid={Boolean(errors.password)}
              aria-describedby={errors.password ? "password-error" : undefined}
              required
            />
            {errors.password && (
              <p className="field-error" id="password-error">
                {errors.password}
              </p>
            )}
          </div>

          {formError && (
            <p className="form-error" role="alert">
              {formError}
            </p>
          )}

          <button className="login-button" type="submit" disabled={isSubmitting}>
            {isSubmitting ? "Signing in..." : "Sign in"}
          </button>
        </form>

        <Link className="login-card__health-link" to="/health">
          Check API connection
        </Link>
      </section>
    </main>
  );
}
