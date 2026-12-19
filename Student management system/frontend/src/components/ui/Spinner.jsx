import "./Spinner.css";

export default function Spinner({ label = "Loading...", fullPage = false }) {
  return (
    <div
      className={`spinner-wrap ${fullPage ? "spinner-wrap--full" : ""}`}
      role="status"
      aria-live="polite"
    >
      <div className="spinner" aria-hidden="true" />
      <span className="spinner-wrap__label">{label}</span>
    </div>
  );
}
