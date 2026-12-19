import { useEffect, useState } from "react";

import { getHealth } from "../api/health.js";

export default function HealthPage() {
  const [status, setStatus] = useState("checking");
  const [errorMessage, setErrorMessage] = useState("");
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();

    async function checkApi() {
      setStatus("checking");
      setErrorMessage("");

      try {
        const health = await getHealth(controller.signal);
        setStatus(health.status);
      } catch (error) {
        if (controller.signal.aborted) {
          return;
        }
        setStatus("error");
        setErrorMessage(
          error.response?.data?.error?.message ||
            "Could not reach the API. Check that the backend is running.",
        );
      }
    }

    checkApi();
    return () => controller.abort();
  }, [attempt]);

  const isChecking = status === "checking";
  const isHealthy = status === "ok";

  return (
    <main className="health-page">
      <section className="health-card" aria-labelledby="page-title">
        <p className="health-card__eyebrow">MILESTONE 0</p>
        <h1 id="page-title">Student Management System</h1>
        <p className="health-card__intro">
          A simple first step: checking that the app can reach its API.
        </p>

        <div
          className={`health-status${isHealthy ? " health-status--success" : ""}`}
          role={status === "error" ? "alert" : "status"}
          aria-live={status === "error" ? "assertive" : "polite"}
        >
          <span className="health-status__indicator" aria-hidden="true" />
          <span>
            {isChecking && "Checking API..."}
            {isHealthy && "API OK"}
            {status === "error" && errorMessage}
          </span>
        </div>

        {!isChecking && !isHealthy && (
          <button
            className="retry-button"
            type="button"
            onClick={() => setAttempt((value) => value + 1)}
          >
            Try again
          </button>
        )}
      </section>
    </main>
  );
}
