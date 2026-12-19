import { useEffect, useMemo, useState } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router-dom";

import { deleteCourse, getCourse, getCourseStudents } from "../../api/courses.js";
import { enrollStudent, unenrollStudent } from "../../api/enrollments.js";
import { getStudents } from "../../api/students.js";
import { getErrorMessage } from "../../utils/errors.js";

export default function CourseDetailPage() {
  const { courseId } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const [course, setCourse] = useState(null);
  const [enrolled, setEnrolled] = useState([]);
  const [activeStudents, setActiveStudents] = useState([]);
  const [search, setSearch] = useState("");
  const [selectedStudent, setSelectedStudent] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [notice, setNotice] = useState(location.state?.notice || "");
  const [retryVersion, setRetryVersion] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    setIsLoading(true);
    setErrorMessage("");
    Promise.all([
      getCourse(courseId, controller.signal),
      getCourseStudents(courseId, controller.signal),
      getStudents({ status: "active", per_page: 50 }, controller.signal),
    ])
      .then(([courseData, enrolledData, studentsResponse]) => {
        setCourse(courseData);
        setEnrolled(enrolledData);
        setActiveStudents(studentsResponse.data);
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
  }, [courseId, retryVersion]);

  const enrolledIds = useMemo(
    () => new Set(enrolled.map((item) => item.student.id)),
    [enrolled],
  );
  const availableStudents = activeStudents.filter((student) => {
    const text = `${student.roll_number} ${student.first_name} ${student.last_name}`;
    return !enrolledIds.has(student.id) && text.toLowerCase().includes(search.toLowerCase());
  });

  async function handleEnroll(event) {
    event.preventDefault();
    if (!selectedStudent) {
      return;
    }
    setIsSaving(true);
    setErrorMessage("");
    try {
      await enrollStudent(selectedStudent, courseId);
      const [courseData, studentsData] = await Promise.all([
        getCourse(courseId),
        getCourseStudents(courseId),
      ]);
      setCourse(courseData);
      setEnrolled(studentsData);
      setSelectedStudent("");
      setSearch("");
      setNotice("Student enrolled successfully");
    } catch (error) {
      setErrorMessage(getErrorMessage(error));
    } finally {
      setIsSaving(false);
    }
  }

  async function handleUnenroll(enrollment) {
    const name = `${enrollment.student.first_name} ${enrollment.student.last_name}`;
    const confirmed = window.confirm(
      `Unenroll ${name} from ${course.code}? Their attendance and marks for this course will be deleted.`,
    );
    if (!confirmed) {
      return;
    }
    setErrorMessage("");
    try {
      await unenrollStudent(enrollment.enrollment_id);
      setEnrolled((current) =>
        current.filter((item) => item.enrollment_id !== enrollment.enrollment_id),
      );
      setCourse((current) => ({
        ...current,
        enrollment_count: Math.max(0, current.enrollment_count - 1),
      }));
      setNotice(`${name} was unenrolled`);
    } catch (error) {
      setErrorMessage(getErrorMessage(error));
    }
  }

  async function handleDeleteCourse() {
    const confirmed = window.confirm(`Delete ${course.code} — ${course.title}?`);
    if (!confirmed) {
      return;
    }
    try {
      await deleteCourse(courseId);
      navigate("/courses", { replace: true });
    } catch (error) {
      setErrorMessage(getErrorMessage(error));
    }
  }

  if (isLoading) {
    return <p className="page-status" role="status">Loading course…</p>;
  }
  if (errorMessage && !course) {
    return (
      <main className="page-shell">
        <h1>Course unavailable</h1>
        <p role="alert">{errorMessage}</p>
        <button type="button" onClick={() => setRetryVersion((value) => value + 1)}>
          Retry
        </button>
      </main>
    );
  }

  return (
    <main className="page-shell">
      <p><Link to="/courses">← Back to courses</Link></p>
      <header className="page-header">
        <div>
          <p className="page-header__eyebrow">{course.code} · {course.department.code}</p>
          <h1>{course.title}</h1>
        </div>
        <Link className="students-page__add" to={`/courses/${course.id}/edit`}>
          Edit course
        </Link>
      </header>
      {notice && <p role="status">{notice}</p>}
      {errorMessage && <p className="course-state" role="alert">{errorMessage}</p>}
      <dl className="student-detail-list">
        <div><dt>Department</dt><dd>{course.department.name}</dd></div>
        <div><dt>Semester</dt><dd>{course.semester}</dd></div>
        <div><dt>Credits</dt><dd>{course.credits}</dd></div>
        <div><dt>Enrolled students</dt><dd>{course.enrollment_count}</dd></div>
        <div><dt>Description</dt><dd>{course.description || "—"}</dd></div>
      </dl>
      <section aria-labelledby="enroll-student-heading">
        <h2 id="enroll-student-heading">Enroll a student</h2>
        <form className="course-enrollment-form" onSubmit={handleEnroll}>
          <div>
            <label htmlFor="student-search">Find active student</label>
            <input
              id="student-search"
              type="search"
              value={search}
              onChange={(event) => {
                setSearch(event.target.value);
                setSelectedStudent("");
              }}
              placeholder="Search by name or roll number"
            />
          </div>
          <div>
            <label htmlFor="student-picker">Available students</label>
            <select
              id="student-picker"
              value={selectedStudent}
              onChange={(event) => setSelectedStudent(event.target.value)}
              required
            >
              <option value="">Select a student</option>
              {availableStudents.map((student) => (
                <option key={student.id} value={student.id}>
                  {student.roll_number} — {student.first_name} {student.last_name}
                </option>
              ))}
            </select>
          </div>
          <button type="submit" disabled={isSaving || availableStudents.length === 0}>
            {isSaving ? "Enrolling…" : "Enroll"}
          </button>
        </form>
      </section>
      <section aria-labelledby="enrolled-students-heading">
        <h2 id="enrolled-students-heading">Enrolled students</h2>
        {enrolled.length === 0 ? (
          <p>No students enrolled.</p>
        ) : (
          <div className="students-table-wrap">
            <table className="students-table">
              <caption className="visually-hidden">Enrolled students</caption>
              <thead>
                <tr>
                  <th scope="col">Roll number</th>
                  <th scope="col">Name</th>
                  <th scope="col"><span className="visually-hidden">Actions</span></th>
                </tr>
              </thead>
              <tbody>
                {enrolled.map((item) => (
                  <tr key={item.enrollment_id}>
                    <td>
                      <Link to={`/students/${item.student.id}`}>
                        {item.student.roll_number}
                      </Link>
                    </td>
                    <td>{item.student.first_name} {item.student.last_name}</td>
                    <td>
                      <button type="button" onClick={() => handleUnenroll(item)}>
                        Unenroll
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
      <section className="course-danger-zone" aria-labelledby="delete-course-heading">
        <h2 id="delete-course-heading">Delete course</h2>
        <p>A course can only be deleted when it has no enrolled students.</p>
        <button type="button" onClick={handleDeleteCourse}>Delete course</button>
      </section>
    </main>
  );
}
