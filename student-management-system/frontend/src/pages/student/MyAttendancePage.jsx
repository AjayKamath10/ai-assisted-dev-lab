import { useEffect, useState } from "react";

import { getMyAttendance } from "../../api/me.js";
import { getErrorMessage } from "../../utils/errors.js";

export default function MyAttendancePage() {
  const [attendance, setAttendance] = useState([]);
  const [errorMessage, setErrorMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const controller = new AbortController();
    getMyAttendance(controller.signal)
      .then(setAttendance)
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
  }, []);

  if (isLoading) {
    return <p className="page-status" role="status">Loading attendance…</p>;
  }
  if (errorMessage) {
    return <p className="page-shell" role="alert">{errorMessage}</p>;
  }

  return (
    <main className="page-shell">
      <h1>My attendance</h1>
      {attendance.length === 0 ? (
        <p>No attendance records yet.</p>
      ) : (
        <div className="students-table-wrap">
          <table className="students-table">
            <caption className="visually-hidden">Attendance by course</caption>
            <thead>
              <tr>
                <th scope="col">Course</th>
                <th scope="col">Classes held</th>
                <th scope="col">Present</th>
                <th scope="col">Attendance</th>
                <th scope="col">Status</th>
              </tr>
            </thead>
            <tbody>
              {attendance.map((item) => (
                <tr key={item.course.id}>
                  <td>{item.course.code} — {item.course.title}</td>
                  <td>{item.classes_held}</td>
                  <td>{item.present}</td>
                  <td>{item.percentage == null ? "No classes yet" : `${item.percentage}%`}</td>
                  <td>
                    {item.is_low ? (
                      <span className="status-badge status-badge--inactive">Low</span>
                    ) : item.classes_held > 0 ? "Good" : "—"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </main>
  );
}
