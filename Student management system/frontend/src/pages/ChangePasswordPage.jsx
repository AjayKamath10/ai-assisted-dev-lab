import { useState } from "react";
import { changePassword } from "../api/auth";
import PageHeader from "../components/layout/PageHeader";
import Button from "../components/ui/Button";
import Input from "../components/ui/Input";
import { useToast } from "../context/ToastContext";
import { getErrorMessage, getFieldErrors } from "../utils/errors";
import { validateNewPassword } from "../utils/validators";

const INITIAL_VALUES = {
  current_password: "",
  new_password: "",
  confirm_password: "",
};

export default function ChangePasswordPage() {
  const { showSuccess, showError } = useToast();
  const [values, setValues] = useState(INITIAL_VALUES);
  const [errors, setErrors] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  const validateField = (name, value, currentValues) => {
    if (name === "current_password") {
      return value ? "" : "Enter your current password";
    }
    if (name === "new_password") {
      return validateNewPassword(value);
    }
    if (name === "confirm_password") {
      return value === currentValues.new_password ? "" : "Passwords do not match";
    }
    return "";
  };

  const handleChange = (event) => {
    const { name, value } = event.target;
    const nextValues = { ...values, [name]: value };
    setValues(nextValues);
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: validateField(name, value, nextValues) }));
    }
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    const nextErrors = {
      current_password: validateField("current_password", values.current_password, values),
      new_password: validateField("new_password", values.new_password, values),
      confirm_password: validateField("confirm_password", values.confirm_password, values),
    };
    const filtered = Object.fromEntries(Object.entries(nextErrors).filter(([, msg]) => msg));
    if (Object.keys(filtered).length > 0) {
      setErrors(filtered);
      return;
    }

    setIsSubmitting(true);
    try {
      await changePassword({
        current_password: values.current_password,
        new_password: values.new_password,
      });
      setValues(INITIAL_VALUES);
      setErrors({});
      showSuccess("Password updated successfully");
    } catch (err) {
      const fieldErrors = getFieldErrors(err);
      if (Object.keys(fieldErrors).length > 0) {
        setErrors(fieldErrors);
      } else {
        showError(getErrorMessage(err));
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="stack">
      <PageHeader
        title="Change Password"
        subtitle="Use at least 8 characters with a letter and a number."
      />
      <section className="card">
        <form className="stack" onSubmit={handleSubmit} noValidate>
          <Input
            id="current_password"
            name="current_password"
            type="password"
            label="Current password"
            autoComplete="current-password"
            required
            value={values.current_password}
            onChange={handleChange}
            error={errors.current_password}
          />
          <Input
            id="new_password"
            name="new_password"
            type="password"
            label="New password"
            autoComplete="new-password"
            required
            value={values.new_password}
            onChange={handleChange}
            error={errors.new_password}
          />
          <Input
            id="confirm_password"
            name="confirm_password"
            type="password"
            label="Confirm new password"
            autoComplete="new-password"
            required
            value={values.confirm_password}
            onChange={handleChange}
            error={errors.confirm_password}
          />
          <div className="row row--end">
            <Button type="submit" disabled={isSubmitting}>
              {isSubmitting ? "Saving..." : "Update Password"}
            </Button>
          </div>
        </form>
      </section>
    </div>
  );
}
