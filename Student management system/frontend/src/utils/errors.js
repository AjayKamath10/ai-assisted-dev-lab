export function getErrorMessage(err, fallback = "Something went wrong. Please try again.") {
  if (!err) return fallback;
  const apiError = err.response?.data?.error;
  if (apiError?.message) return apiError.message;
  if (err.message === "Network Error") {
    return "Cannot connect to the server. Make sure the backend is running.";
  }
  return err.message || fallback;
}

export function getFieldErrors(err) {
  const details = err?.response?.data?.error?.details;
  if (details && typeof details === "object") {
    return details;
  }
  return {};
}
