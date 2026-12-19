import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { getDepartments } from "../../api/departments.js";
import { getStudents } from "../../api/students.js";
import useDebounce from "../../hooks/useDebounce.js";
import { getErrorMessage } from "../../utils/errors.js";
import "./StudentsListPage.css";

const PER_PAGE = 10;

export default function StudentsListPage() {
  const [search, setSearch] = useState("");
  const [departmentId, setDepartmentId] = useState("");
  const [semester, setSemester] = useState("");
  const [status, setStatus] = useState("");
  const [page, setPage] = useState(1);
  const [departments, setDepartments] = useState([]);
  const [departmentError, setDepartmentError] = useState("");
  const [result, setResult] = useState(null);
  const [errorMessage, setErrorMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [retryVersion, setRetryVersion] = useState(0);
  const debouncedSearch = useDebounce(search.trim(), 300);

  useEffect(() => {
    const controller = new AbortController();
    getDepartments()
      .then(setDepartments)
      .catch((error) => {
        if (!controller.signal.aborted) {
          setDepartmentError(getErrorMessage(error));
        }
      });
    return () => controller.abort();
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    setIsLoading(true);
    setErrorMessage("");
    getStudents(
      {
        q: debouncedSearch || undefined,
        department_id: departmentId || undefined,
        semester: semester || undefined,
        status: status || undefined,
        page,
        per_page: PER_PAGE,
      },
      controller.signal,
    )
      .then(setResult)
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
  }, [debouncedSearch, departmentId, semester, status, page, retryVersion]);

  function clearFilters() {
    setSearch("");
    setDepartmentId("");
    setSemester("");
    setStatus("");
    setPage(1);
  }

  function retry() {
    setRetryVersion((current) => current + 1);
  }

  const students = result?.data || [];
  const meta = result?.meta;

  return (
    <main className="page-shell students-page">
      <header className="page-header">
        <div>
          <p className="page-header__eyebrow">Admin</p>
          <h1>Students</h1>
        </div>
        <Link className="students-page__add" to="/students/new">
          Add student
        </Link>
      </header>
      <section className="students-filters" aria-label="Search and filter students">
        <div className="students-filters__field students-filters__search">
          <label htmlFor="student-search">Search students</label>
          <input
            id="student-search"
            type="search"
            value={search}
            placeholder="Name, roll number, or email"
            onChange={(event) => {
              setSearch(event.target.value);
              setPage(1);
            }}
          />
        </div>
        <div className="students-filters__field">
          <label htmlFor="department-filter">Department</label>
          <select
            id="department-filter"
            value={departmentId}
            onChange={(event) => {
              setDepartmentId(event.target.value);
              setPage(1);
            }}
          >
            <option value="">All departments</option>
            {departments.map((department) => (
              <option key={department.id} value={department.id}>
                {department.code} — {department.name}
              </option>
            ))}
          </select>
        </div>
        <div className="students-filters__field">
          <label htmlFor="semester-filter">Semester</label>
          <select
            id="semester-filter"
            value={semester}
            onChange={(event) => {
              setSemester(event.target.value);
              setPage(1);
            }}
          >
            <option value="">All semesters</option>
            {Array.from({ length: 8 }, (_, index) => index + 1).map((value) => (
              <option key={value} value={value}>
                Semester {value}
              </option>
            ))}
          </select>
        </div>
        <div className="students-filters__field">
          <label htmlFor="status-filter">Status</label>
          <select
            id="status-filter"
            value={status}
            onChange={(event) => {
              setStatus(event.target.value);
              setPage(1);
            }}
          >
            <option value="">All statuses</option>
            <option value="active">Active</option>
            <option value="inactive">Inactive</option>
          </select>
        </div>
        <button className="students-filters__clear" type="button" onClick={clearFilters}>
          Clear filters
        </button>
      </section>
      {departmentError && (
        <p className="students-page__notice" role="alert">
          Department filters unavailable: {departmentError}
        </p>
      )}
      {isLoading && <p className="page-status" role="status">Loading students…</p>}
      {!isLoading && errorMessage && (
        <section className="students-page__state" role="alert">
          <p>{errorMessage}</p>
          <button type="button" onClick={retry}>Retry</button>
        </section>
      )}
      {!isLoading && !errorMessage && students.length === 0 && (
        <p className="students-page__empty" role="status">
          No students match your search
        </p>
      )}
      {!isLoading && !errorMessage && students.length > 0 && (
        <>
          <div className="students-table-wrap">
            <table className="students-table">
              <caption className="visually-hidden">Student records</caption>
              <thead>
                <tr>
                  <th scope="col">Roll number</th>
                  <th scope="col">Name</th>
                  <th scope="col">Email</th>
                  <th scope="col">Department</th>
                  <th scope="col">Semester</th>
                  <th scope="col">Status</th>
                </tr>
              </thead>
              <tbody>
                {students.map((student) => (
                  <tr key={student.id}>
                    <td>
                      <Link to={`/students/${student.id}`}>{student.roll_number}</Link>
                    </td>
                    <td>{student.first_name} {student.last_name}</td>
                    <td>{student.email}</td>
                    <td>{student.department.code}</td>
                    <td>{student.semester}</td>
                    <td>
                      <span className={`status-badge status-badge--${student.status}`}>
                        {student.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <nav className="students-pagination" aria-label="Student list pages">
            <p>
              Page {meta.page} of {meta.pages} · {meta.total} students
            </p>
            <div className="students-pagination__actions">
              <button
                type="button"
                disabled={page <= 1}
                onClick={() => setPage((current) => current - 1)}
              >
                Previous
              </button>
              <button
                type="button"
                disabled={page >= meta.pages}
                onClick={() => setPage((current) => current + 1)}
              >
                Next
              </button>
            </div>
          </nav>
        </>
      )}
    </main>
  );
}
