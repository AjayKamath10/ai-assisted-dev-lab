import { useEffect, useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import Button from "../components/ui/Button";
import Input from "../components/ui/Input";
import { useAuth } from "../context/AuthContext";
import { ROLES, SESSION_EXPIRED_KEY } from "../utils/constants";
import { getErrorMessage, getFieldErrors } from "../utils/errors";
import { validateEmail } from "../utils/validators";
import "./LoginPage.css";

export default function LoginPage() {
  const { user, isAuthenticated, login } = useAuth();
  const navigate = useNavigate();

  const [values, setValues] = useState({ email: "", password: "" });
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState("");
  const [sessionNotice, setSessionNotice] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (sessionStorage.getItem(SESSION_EXPIRED_KEY)) {
      setSessionNotice("Session expired, please log in again");
      sessionStorage.removeItem(SESSION_EXPIRED_KEY);
    }
  }, []);

  if (isAuthenticated && user) {
    const dest = user.role === ROLES.ADMIN ? "/dashboard" : "/me";
    return <Navigate to={dest} replace />;
  }

  const handleChange = (event) => {
    const { name, value } = event.target;
    setValues((prev) => ({ ...prev, [name]: value }));
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: "" }));
    }
    if (formError) setFormError("");
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    const nextErrors = {};
    const emailErr = validateEmail(values.email);
    if (emailErr) nextErrors.email = emailErr;
    if (!values.password) nextErrors.password = "Enter your password";

    if (Object.keys(nextErrors).length > 0) {
      setErrors(nextErrors);
      return;
    }

    setIsSubmitting(true);
    setFormError("");
    setSessionNotice("");

    try {
      const loggedInUser = await login(values.email.trim(), values.password);
      const dest = loggedInUser.role === ROLES.ADMIN ? "/dashboard" : "/me";
      navigate(dest, { replace: true });
    } catch (err) {
      const fieldErrors = getFieldErrors(err);
      if (Object.keys(fieldErrors).length > 0) {
        setErrors(fieldErrors);
      } else {
        setFormError(getErrorMessage(err, "Invalid email or password"));
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <main className="login-page">
      <section className="login-card" aria-labelledby="login-heading">
        <div className="login-card__header">
          <h1 id="login-heading" className="login-card__title">
            Student Management System
          </h1>
          <p className="login-card__subtitle">Sign in to your account</p>
        </div>

        {sessionNotice && (
          <div className="alert-banner alert-banner--warning" role="status">
            {sessionNotice}
          </div>
        )}

        {formError && (
          <div className="alert-banner alert-banner--error" role="alert">
            {formError}
          </div>
        )}

        <form className="login-card__form" onSubmit={handleSubmit} noValidate>
          <Input
            id="email"
            name="email"
            type="email"
            label="Email"
            autoComplete="email"
            required
            value={values.email}
            onChange={handleChange}
            error={errors.email}
            placeholder="admin@sms.test"
          />

          <Input
            id="password"
            name="password"
            type="password"
            label="Password"
            autoComplete="current-password"
            required
            value={values.password}
            onChange={handleChange}
            error={errors.password}
          />

          <Button type="submit" fullWidth disabled={isSubmitting}>
            {isSubmitting ? "Signing in..." : "Sign in"}
          </Button>
        </form>
      </section>
    </main>
  );
}
