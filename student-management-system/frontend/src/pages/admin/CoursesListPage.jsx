import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { getCourses } from "../../api/courses.js";
import { getDepartments } from "../../api/departments.js";
import useDebounce from "../../hooks/useDebounce.js";
import { getErrorMessage } from "../../utils/errors.js";
import "./StudentsListPage.css";
import "./CoursesListPage.css";

const PER_PAGE = 10;

export default function CoursesListPage() {
  const [search, setSearch] = useState("");
  const [departmentId, setDepartmentId] = useState("");
  const [semester, setSemester] = useState("");
  const [departments, setDepartments] = useState([]);
  const [result, setResult] = useState(null);
  const [errorMessage, setErrorMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [retryVersion, setRetryVersion] = useState(0);
  const debouncedSearch = useDebounce(search.trim(), 300);

  useEffect(() => {
    const controller = new AbortController();
    getDepartments()
      .then(setDepartments)
      .catch((error) => {
        if (!controller.signal.aborted) {
          setErrorMessage(getErrorMessage(error));
        }
      });
    return () => controller.abort();
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    setIsLoading(true);
    setErrorMessage("");
    getCourses(
      {
        q: debouncedSearch || undefined,
        department_id: departmentId || undefined,
        semester: semester || undefined,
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
  }, [debouncedSearch, departmentId, semester, page, retryVersion]);

  const courses = result?.data || [];
  const meta = result?.meta;

  return (
    <main className="page-shell">
      <header className="page-header">
        <div>
          <p className="page-header__eyebrow">Admin</p>
          <h1>Courses</h1>
        </div>
        <Link className="students-page__add" to="/courses/new">Add course</Link>
      </header>
      <section className="course-filters" aria-label="Search and filter courses">
        <div>
          <label htmlFor="course-search">Search courses</label>
          <input
            id="course-search"
            type="search"
            value={search}
            placeholder="Course code or title"
            onChange={(event) => {
              setSearch(event.target.value);
              setPage(1);
            }}
          />
        </div>
        <div>
          <label htmlFor="course-department">Department</label>
          <select
            id="course-department"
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
        <div>
          <label htmlFor="course-semester">Semester</label>
          <select
            id="course-semester"
            value={semester}
            onChange={(event) => {
              setSemester(event.target.value);
              setPage(1);
            }}
          >
            <option value="">All semesters</option>
            {Array.from({ length: 8 }, (_, index) => index + 1).map((value) => (
              <option key={value} value={value}>Semester {value}</option>
            ))}
          </select>
        </div>
        <button
          type="button"
          onClick={() => {
            setSearch("");
            setDepartmentId("");
            setSemester("");
            setPage(1);
          }}
        >
          Clear filters
        </button>
      </section>
      {isLoading && <p className="page-status" role="status">Loading courses…</p>}
      {!isLoading && errorMessage && (
        <section className="course-state" role="alert">
          <p>{errorMessage}</p>
          <button type="button" onClick={() => setRetryVersion((value) => value + 1)}>
            Retry
          </button>
        </section>
      )}
      {!isLoading && !errorMessage && courses.length === 0 && (
        <p className="course-state" role="status">No courses match your search</p>
      )}
      {!isLoading && !errorMessage && courses.length > 0 && (
        <>
          <div className="students-table-wrap">
            <table className="students-table">
              <caption className="visually-hidden">Course records</caption>
              <thead>
                <tr>
                  <th scope="col">Code</th>
                  <th scope="col">Title</th>
                  <th scope="col">Department</th>
                  <th scope="col">Semester</th>
                  <th scope="col">Credits</th>
                  <th scope="col">Enrolled</th>
                </tr>
              </thead>
              <tbody>
                {courses.map((course) => (
                  <tr key={course.id}>
                    <td><Link to={`/courses/${course.id}`}>{course.code}</Link></td>
                    <td>{course.title}</td>
                    <td>{course.department.code}</td>
                    <td>{course.semester}</td>
                    <td>{course.credits}</td>
                    <td>{course.enrollment_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <nav className="students-pagination" aria-label="Course list pages">
            <p>Page {meta.page} of {meta.pages} · {meta.total} courses</p>
            <div className="students-pagination__actions">
              <button
                type="button"
                disabled={page <= 1}
                onClick={() => setPage((value) => value - 1)}
              >
                Previous
              </button>
              <button
                type="button"
                disabled={page >= meta.pages}
                onClick={() => setPage((value) => value + 1)}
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
