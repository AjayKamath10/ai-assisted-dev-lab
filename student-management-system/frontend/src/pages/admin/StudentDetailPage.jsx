import { useEffect, useState } from "react";
import { Link, useLocation, useParams } from "react-router-dom";

import {
  getStudent,
  getStudentAttendance,
  getStudentCourses,
  getStudentMarks,
  deactivateStudent,
  reactivateStudent,
} from "../../api/students.js";
import { getErrorMessage } from "../../utils/errors.js";

export default function StudentDetailPage() {
  const { studentId } = useParams();
  const location = useLocation();
  const [detail, setDetail] = useState(null);
  const [errorMessage, setErrorMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [actionError, setActionError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    setIsLoading(true);
    setErrorMessage("");

    Promise.all([
      getStudent(studentId, controller.signal),
      getStudentCourses(studentId, controller.signal),
      getStudentAttendance(studentId, controller.signal),
      getStudentMarks(studentId, controller.signal),
    ])
      .then(([student, courses, attendance, marks]) => {
        setDetail({ student, courses, attendance, marks });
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
  }, [studentId]);

  async function handleStatusChange() {
    const action = detail.student.status === "active" ? "deactivate" : "reactivate";
    if (
      action === "deactivate" &&
      !window.confirm(
        `Deactivate ${detail.student.first_name} ${detail.student.last_name}? ` +
          "They will no longer be able to log in.",
      )
    ) {
      return;
    }
    setActionError("");
    try {
      const result =
        action === "deactivate"
          ? await deactivateStudent(studentId)
          : await reactivateStudent(studentId);
      setDetail((current) => ({
        ...current,
        student: { ...current.student, status: result.status },
      }));
    } catch (error) {
      setActionError(getErrorMessage(error));
    }
  }

  if (isLoading) {
    return <p className="page-status" role="status">Loading student details…</p>;
  }
  if (errorMessage) {
    return (
      <main className="page-shell">
        <h1>Student details unavailable</h1>
        <p role="alert">{errorMessage}</p>
        <Link to="/students">Back to students</Link>
      </main>
    );
  }

  const { student, courses, attendance, marks } = detail;

  return (
    <main className="page-shell">
      <p><Link to="/students">← Back to students</Link></p>
      <header className="page-header">
        <div>
          <p className="page-header__eyebrow">{student.roll_number}</p>
          <h1>{student.first_name} {student.last_name}</h1>
        </div>
        <span className={`status-badge status-badge--${student.status}`}>
          {student.status}
        </span>
      </header>
      {location.state?.notice && <p role="status">{location.state.notice}</p>}
      <p><Link to={`/students/${student.id}/edit`}>Edit student</Link></p>
      {actionError && <p role="alert">{actionError}</p>}
      <button type="button" onClick={handleStatusChange}>
        {student.status === "active" ? "Deactivate student" : "Reactivate student"}
      </button>
      <section aria-labelledby="student-profile-heading">
        <h2 id="student-profile-heading">Profile</h2>
        <dl className="student-detail-list">
          <div><dt>Email</dt><dd>{student.email}</dd></div>
          <div><dt>Date of birth</dt><dd>{student.dob}</dd></div>
          <div><dt>Gender</dt><dd>{student.gender}</dd></div>
          <div><dt>Phone</dt><dd>{student.phone || "—"}</dd></div>
          <div><dt>Address</dt><dd>{student.address || "—"}</dd></div>
          <div><dt>Department</dt><dd>{student.department.name}</dd></div>
          <div><dt>Semester</dt><dd>{student.semester}</dd></div>
        </dl>
      </section>
      <section aria-labelledby="student-courses-heading">
        <h2 id="student-courses-heading">Courses</h2>
        {courses.length === 0 ? (
          <p>No courses enrolled.</p>
        ) : (
          <ul className="student-detail-courses">
            {courses.map(({ course }) => {
              const courseAttendance = attendance.find(
                (item) => item.course.id === course.id,
              );
              const courseMarks = marks.find((item) => item.course.id === course.id);
              return (
                <li key={course.id}>
                  <h3>{course.code} — {course.title}</h3>
                  <p>
                    Attendance:{" "}
                    {courseAttendance?.percentage === null ||
                    courseAttendance?.percentage === undefined
                      ? "No classes yet"
                      : `${courseAttendance.percentage}%`}
                    {courseAttendance?.is_low && (
                      <span className="status-badge status-badge--inactive">Low</span>
                    )}
                  </p>
                  <p>
                    Marks: {courseMarks?.percentage == null
                      ? "—"
                      : `${courseMarks.percentage}% (${courseMarks.grade})`}
                  </p>
                </li>
              );
            })}
          </ul>
        )}
      </section>
    </main>
  );
}
