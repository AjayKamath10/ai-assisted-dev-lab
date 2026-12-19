import "./Input.css";

export default function Input({
  id,
  label,
  error = "",
  hint = "",
  required = false,
  multiline = false,
  className = "",
  ...rest
}) {
  const errorId = error ? `${id}-error` : undefined;
  const inputClasses = [
    "form-field__input",
    multiline ? "form-field__textarea" : "",
    error ? "form-field__input--error" : "",
    className,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <div className="form-field">
      {label && (
        <label htmlFor={id} className="form-field__label">
          {label}
          {required && <span className="form-field__required" aria-hidden="true">*</span>}
        </label>
      )}
      {multiline ? (
        <textarea
          id={id}
          className={inputClasses}
          aria-invalid={Boolean(error)}
          aria-describedby={errorId}
          {...rest}
        />
      ) : (
        <input
          id={id}
          className={inputClasses}
          aria-invalid={Boolean(error)}
          aria-describedby={errorId}
          {...rest}
        />
      )}
      {hint && !error && <p className="form-field__hint">{hint}</p>}
      {error && (
        <p id={errorId} className="field-error">
          {error}
        </p>
      )}
    </div>
  );
}
