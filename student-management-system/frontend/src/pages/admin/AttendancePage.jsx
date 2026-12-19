import { useEffect, useState } from "react";

import { getAttendance, saveAttendance } from "../../api/attendance.js";
import { getCourses } from "../../api/courses.js";
import { getErrorMessage } from "../../utils/errors.js";

function today() {
  return new Date().toISOString().slice(0, 10);
}

export default function AttendancePage() {
  const [courses, setCourses] = useState([]);
  const [courseId, setCourseId] = useState("");
  const [date, setDate] = useState(today());
  const [roster, setRoster] = useState([]);
  const [errorMessage, setErrorMessage] = useState("");
  const [notice, setNotice] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [retryVersion, setRetryVersion] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    getCourses({ per_page: 50 }, controller.signal)
      .then((response) => {
        setCourses(response.data);
        if (response.data.length) {
          setCourseId(String(response.data[0].id));
        }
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
  }, []);

  useEffect(() => {
    if (!courseId || !date) {
      return undefined;
    }
    const controller = new AbortController();
    setIsLoading(true);
    setErrorMessage("");
    getAttendance(courseId, date, controller.signal)
      .then((records) => {
        setRoster(records.map((record) => ({
          ...record,
          status: record.status || "present",
        })));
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
  }, [courseId, date, retryVersion]);

  function markAll(status) {
    setRoster((current) => current.map((record) => ({ ...record, status })));
  }

  function setStatus(studentId, status) {
    setRoster((current) =>
      current.map((record) =>
        record.student_id === studentId ? { ...record, status } : record,
      ),
    );
  }

  async function handleSave(event) {
    event.preventDefault();
    setIsSaving(true);
    setErrorMessage("");
    setNotice("");
    try {
      const result = await saveAttendance(
        courseId,
        date,
        roster.map(({ student_id, status }) => ({ student_id, status })),
      );
      setNotice(`Saved attendance for ${result.saved} students.`);
    } catch (error) {
      setErrorMessage(getErrorMessage(error));
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <main className="page-shell">
      <h1>Attendance</h1>
      <section className="course-filters" aria-label="Attendance selection">
        <div>
          <label htmlFor="attendance-course">Course</label>
          <select
            id="attendance-course"
            value={courseId}
            onChange={(event) => setCourseId(event.target.value)}
          >
            {courses.map((course) => (
              <option key={course.id} value={course.id}>
                {course.code} — {course.title}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label htmlFor="attendance-date">Date</label>
          <input
            id="attendance-date"
            type="date"
            max={today()}
            value={date}
            onChange={(event) => setDate(event.target.value)}
          />
        </div>
      </section>
      {isLoading && <p role="status">Loading attendance roster…</p>}
      {!isLoading && errorMessage && (
        <section className="course-state" role="alert">
          <p>{errorMessage}</p>
          <button type="button" onClick={() => setRetryVersion((value) => value + 1)}>
            Retry
          </button>
        </section>
      )}
      {!isLoading && !errorMessage && (
        <form onSubmit={handleSave}>
          <div className="students-pagination__actions">
            <button type="button" onClick={() => markAll("present")}>Mark all present</button>
            <button type="button" onClick={() => markAll("absent")}>Mark all absent</button>
          </div>
          {roster.length === 0 ? (
            <p>No active students are enrolled in this course.</p>
          ) : (
            <div className="students-table-wrap">
              <table className="students-table">
                <caption className="visually-hidden">Attendance roster</caption>
                <thead>
                  <tr>
                    <th scope="col">Roll number</th>
                    <th scope="col">Student</th>
                    <th scope="col">Attendance status</th>
                  </tr>
                </thead>
                <tbody>
                  {roster.map((record) => (
                    <tr key={record.student_id}>
                      <td>{record.roll_number}</td>
                      <td>{record.name}</td>
                      <td>
                        <label className="attendance-choice">
                          <span className="visually-hidden">
                            Status for {record.name}
                          </span>
                          <select
                            value={record.status}
                            onChange={(event) =>
                              setStatus(record.student_id, event.target.value)
                            }
                          >
                            <option value="present">Present</option>
                            <option value="absent">Absent</option>
                          </select>
                        </label>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          {notice && <p role="status">{notice}</p>}
          <button type="submit" disabled={isSaving || roster.length === 0}>
            {isSaving ? "Saving…" : "Save attendance"}
          </button>
        </form>
      )}
    </main>
  );
}
