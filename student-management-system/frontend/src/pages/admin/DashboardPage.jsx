import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { getDashboardStats } from "../../api/dashboard.js";
import { useAuth } from "../../context/AuthContext.jsx";
import { getErrorMessage } from "../../utils/errors.js";

export default function DashboardPage() {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [stats, setStats] = useState(null);
  const [errorMessage, setErrorMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [retryVersion, setRetryVersion] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    getDashboardStats(controller.signal)
      .then(setStats)
      .catch((error) => {
        if (!controller.signal.aborted) {
          setErrorMessage(getErrorMessage(error));
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setIsLoading(false);
        }
      });
    return () => controller.abort();
  }, [retryVersion]);

  function handleLogout() {
    logout();
    navigate("/login", { replace: true });
  }

  return (
    <main className="page-shell">
      <header className="page-header">
        <div>
          <p className="page-header__eyebrow">Student Management System</p>
          <h1>Admin dashboard</h1>
        </div>
        <button className="page-header__action" type="button" onClick={handleLogout}>
          Log out
        </button>
      </header>
      <p>Welcome, {user?.name}.</p>
      {isLoading && <p role="status">Loading dashboard…</p>}
      {!isLoading && errorMessage && (
        <section role="alert">
          <p>{errorMessage}</p>
          <button type="button" onClick={() => setRetryVersion((value) => value + 1)}>
            Retry
          </button>
        </section>
      )}
      {!isLoading && !errorMessage && stats && (
        <>
          <section className="dashboard-stats" aria-label="Dashboard statistics">
            <article><h2>Active students</h2><p>{stats.total_students}</p></article>
            <article><h2>Courses</h2><p>{stats.total_courses}</p></article>
            <article><h2>Enrollments</h2><p>{stats.total_enrollments}</p></article>
            <article><h2>Departments</h2><p>{stats.total_departments}</p></article>
          </section>
          <section aria-labelledby="recent-students-title">
            <h2 id="recent-students-title">Recently added students</h2>
            {stats.recent_students.length === 0 ? (
              <p>No students have been added.</p>
            ) : (
              <ul>
                {stats.recent_students.map((student) => (
                  <li key={student.id}>
                    <Link to={`/students/${student.id}`}>
                      {student.roll_number} — {student.name}
                    </Link>{" "}
                    · {student.department_code}
                  </li>
                ))}
              </ul>
            )}
          </section>
        </>
      )}
      <nav aria-label="Admin sections">
        <ul>
          <li><Link to="/students">Manage students</Link></li>
          <li><Link to="/courses">Manage courses</Link></li>
          <li><Link to="/attendance">Take attendance</Link></li>
          <li><Link to="/marks">Enter marks</Link></li>
          <li><Link to="/settings/password">Change password</Link></li>
        </ul>
      </nav>
    </main>
  );
}
