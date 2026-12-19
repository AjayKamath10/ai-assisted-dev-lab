import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import {
  getMyAttendance,
  getMyCourses,
  getMyMarks,
  getMyProfile,
} from "../../api/me.js";
import { useAuth } from "../../context/AuthContext.jsx";
import { getErrorMessage } from "../../utils/errors.js";

export default function MyProfilePage() {
  const navigate = useNavigate();
  const { logout } = useAuth();
  const [portal, setPortal] = useState(null);
  const [errorMessage, setErrorMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [retryVersion, setRetryVersion] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    Promise.all([
      getMyProfile(controller.signal),
      getMyCourses(controller.signal),
      getMyAttendance(controller.signal),
      getMyMarks(controller.signal),
    ])
      .then(([profile, courses, attendance, marks]) => {
        setPortal({ profile, courses, attendance, marks });
      })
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

  if (isLoading) {
    return <p className="page-status" role="status">Loading your portal…</p>;
  }
  if (errorMessage) {
    return (
      <main className="page-shell">
        <h1>Your portal is unavailable</h1>
        <p role="alert">{errorMessage}</p>
        <button type="button" onClick={() => setRetryVersion((value) => value + 1)}>
          Retry
        </button>
      </main>
    );
  }

  const { profile, courses, attendance, marks } = portal;

  return (
    <main className="page-shell">
      <header className="page-header">
        <div>
          <p className="page-header__eyebrow">Student portal</p>
          <h1>My profile</h1>
        </div>
        <button className="page-header__action" type="button" onClick={handleLogout}>
          Log out
        </button>
      </header>
      <section aria-labelledby="my-profile-heading">
        <h2 id="my-profile-heading">{profile.first_name} {profile.last_name}</h2>
        <dl className="student-detail-list">
          <div><dt>Roll number</dt><dd>{profile.roll_number}</dd></div>
          <div><dt>Email</dt><dd>{profile.email}</dd></div>
          <div><dt>Department</dt><dd>{profile.department.name}</dd></div>
          <div><dt>Semester</dt><dd>{profile.semester}</dd></div>
          <div><dt>Status</dt><dd>{profile.status}</dd></div>
        </dl>
      </section>
      <section aria-labelledby="my-courses-heading">
        <h2 id="my-courses-heading">My courses</h2>
        {courses.length === 0 ? (
          <p>You are not enrolled in any courses.</p>
        ) : (
          <div className="students-table-wrap">
            <table className="students-table">
              <caption className="visually-hidden">Your courses and results</caption>
              <thead>
                <tr>
                  <th scope="col">Course</th>
                  <th scope="col">Attendance</th>
                  <th scope="col">Marks</th>
                </tr>
              </thead>
              <tbody>
                {courses.map(({ course }) => {
                  const courseAttendance = attendance.find(
                    (item) => item.course.id === course.id,
                  );
                  const courseMarks = marks.find(
                    (item) => item.course.id === course.id,
                  );
                  return (
                    <tr key={course.id}>
                      <td>{course.code} — {course.title}</td>
                      <td>
                        {courseAttendance?.percentage == null
                          ? "No classes yet"
                          : `${courseAttendance.percentage}%`}
                        {courseAttendance?.is_low && (
                          <span className="status-badge status-badge--inactive">Low</span>
                        )}
                      </td>
                      <td>
                        {courseMarks?.percentage == null
                          ? "—"
                          : `${courseMarks.percentage}% · ${courseMarks.grade}`}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
      <nav aria-label="Student portal sections">
        <ul>
          <li><Link to="/me">My profile and courses</Link></li>
          <li><Link to="/me/attendance">My attendance</Link></li>
          <li><Link to="/me/marks">My marks</Link></li>
          <li><Link to="/settings/password">Change password</Link></li>
        </ul>
      </nav>
    </main>
  );
}
