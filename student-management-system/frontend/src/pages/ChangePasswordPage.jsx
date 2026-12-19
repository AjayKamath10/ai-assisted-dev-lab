import { useState } from "react";
import { Link } from "react-router-dom";

import { changePassword } from "../api/auth.js";
import { getErrorMessage } from "../utils/errors.js";

function isValidPassword(value) {
  return value.length >= 8 && /[A-Za-z]/.test(value) && /\d/.test(value);
}

export default function ChangePasswordPage() {
  const [values, setValues] = useState({
    current_password: "",
    new_password: "",
  });
  const [errors, setErrors] = useState({});
  const [formError, setFormError] = useState("");
  const [notice, setNotice] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  function handleChange(event) {
    const { name, value } = event.target;
    setValues((current) => ({ ...current, [name]: value }));
    setErrors((current) => ({ ...current, [name]: "" }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setErrors({});
    setFormError("");
    setNotice("");
    if (!isValidPassword(values.new_password)) {
      setErrors({
        new_password: "Password must be 8+ characters with a letter and a number",
      });
      return;
    }

    setIsSubmitting(true);
    try {
      const response = await changePassword(values);
      setNotice(response.data.message);
      setValues({ current_password: "", new_password: "" });
    } catch (error) {
      const details = error.response?.data?.error?.details;
      if (details) {
        setErrors(details);
      } else {
        setFormError(getErrorMessage(error));
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="page-shell">
      <p><Link to="/">← Home</Link></p>
      <h1>Change password</h1>
      {notice && <p role="status">{notice}</p>}
      {formError && <p role="alert">{formError}</p>}
      <form className="login-card login-form" onSubmit={handleSubmit} noValidate>
        <div className="login-form__field">
          <label htmlFor="current_password">Current password</label>
          <input
            id="current_password"
            name="current_password"
            type="password"
            autoComplete="current-password"
            value={values.current_password}
            onChange={handleChange}
            aria-invalid={Boolean(errors.current_password)}
            aria-describedby={errors.current_password ? "current-password-error" : undefined}
            required
          />
          {errors.current_password && (
            <p className="login-form__error" id="current-password-error">
              {errors.current_password}
            </p>
          )}
        </div>
        <div className="login-form__field">
          <label htmlFor="new_password">New password</label>
          <input
            id="new_password"
            name="new_password"
            type="password"
            autoComplete="new-password"
            value={values.new_password}
            onChange={handleChange}
            aria-invalid={Boolean(errors.new_password)}
            aria-describedby={errors.new_password ? "new-password-error" : undefined}
            required
          />
          {errors.new_password && (
            <p className="login-form__error" id="new-password-error">
              {errors.new_password}
            </p>
          )}
        </div>
        <button className="login-form__submit" type="submit" disabled={isSubmitting}>
          {isSubmitting ? "Updating…" : "Update password"}
        </button>
      </form>
    </main>
  );
}
