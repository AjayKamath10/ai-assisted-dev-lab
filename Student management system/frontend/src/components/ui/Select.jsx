import "./Input.css";

export default function Select({
  id,
  label,
  options = [],
  placeholder = "",
  error = "",
  required = false,
  className = "",
  ...rest
}) {
  const errorId = error ? `${id}-error` : undefined;
  const selectClasses = [
    "form-field__input",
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
      <select
        id={id}
        className={selectClasses}
        aria-invalid={Boolean(error)}
        aria-describedby={errorId}
        {...rest}
      >
        {placeholder && <option value="">{placeholder}</option>}
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
      {error && (
        <p id={errorId} className="field-error">
          {error}
        </p>
      )}
    </div>
  );
}
