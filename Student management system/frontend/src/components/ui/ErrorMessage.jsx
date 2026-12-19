import Button from "./Button";
import "./ErrorMessage.css";

export default function ErrorMessage({ message, onRetry = null }) {
  return (
    <div className="error-box" role="alert">
      <p className="error-box__message">{message}</p>
      {onRetry && (
        <Button variant="secondary" size="sm" onClick={onRetry}>
          Try again
        </Button>
      )}
    </div>
  );
}
