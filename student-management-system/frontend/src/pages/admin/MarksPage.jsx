import { useEffect, useState } from "react";

import { getCourses } from "../../api/courses.js";
import { getMarks, saveMarks } from "../../api/marks.js";
import { getErrorMessage } from "../../utils/errors.js";

const EXAMS = [
  ["internal_1", "Internal 1"],
  ["internal_2", "Internal 2"],
  ["assignment", "Assignment"],
  ["final", "Final"],
];

export default function MarksPage() {
  const [courses, setCourses] = useState([]);
  const [courseId, setCourseId] = useState("");
  const [examType, setExamType] = useState("internal_1");
  const [maxMarks, setMaxMarks] = useState("25");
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
    if (!courseId) {
      return undefined;
    }
    const controller = new AbortController();
    setIsLoading(true);
    setErrorMessage("");
    getMarks(courseId, controller.signal)
      .then((records) => {
        setRoster(records.map((record) => ({
          ...record,
          obtained_marks: record.marks[examType]?.obtained ?? "",
          max_marks: record.marks[examType]?.max ?? Number(maxMarks),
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
  }, [courseId, examType, retryVersion]);

  function updateObtained(studentId, value) {
    setRoster((current) =>
      current.map((record) =>
        record.student_id === studentId
          ? { ...record, obtained_marks: value }
          : record,
      ),
    );
  }

  async function handleSave(event) {
    event.preventDefault();
    setIsSaving(true);
    setErrorMessage("");
    setNotice("");
    const invalid = roster.find(
      (record) =>
        record.obtained_marks === "" ||
        Number(record.obtained_marks) < 0 ||
        Number(record.obtained_marks) > Number(maxMarks),
    );
    if (invalid) {
      setErrorMessage(`Marks must be between 0 and ${maxMarks}`);
      setIsSaving(false);
      return;
    }
    try {
      const result = await saveMarks(
        courseId,
        examType,
        maxMarks,
        roster.map((record) => ({
          student_id: record.student_id,
          obtained_marks: record.obtained_marks,
        })),
      );
      setNotice(`Saved marks for ${result.saved} students.`);
    } catch (error) {
      setErrorMessage(getErrorMessage(error));
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <main className="page-shell">
      <h1>Marks</h1>
      <section className="course-filters" aria-label="Marks assessment selection">
        <div>
          <label htmlFor="marks-course">Course</label>
          <select
            id="marks-course"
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
          <label htmlFor="marks-assessment">Assessment</label>
          <select
            id="marks-assessment"
            value={examType}
            onChange={(event) => setExamType(event.target.value)}
          >
            {EXAMS.map(([value, label]) => (
              <option key={value} value={value}>{label}</option>
            ))}
          </select>
        </div>
        <div>
          <label htmlFor="marks-max">Maximum marks</label>
          <input
            id="marks-max"
            type="number"
            min="1"
            max="100"
            value={maxMarks}
            onChange={(event) => setMaxMarks(event.target.value)}
          />
        </div>
      </section>
      {isLoading && <p role="status">Loading marks roster…</p>}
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
          {roster.length === 0 ? (
            <p>No active students are enrolled in this course.</p>
          ) : (
            <div className="students-table-wrap">
              <table className="students-table">
                <caption className="visually-hidden">Marks entry roster</caption>
                <thead>
                  <tr>
                    <th scope="col">Roll number</th>
                    <th scope="col">Student</th>
                    <th scope="col">Obtained marks (0–{maxMarks})</th>
                    <th scope="col">Current grade</th>
                  </tr>
                </thead>
                <tbody>
                  {roster.map((record) => (
                    <tr key={record.student_id}>
                      <td>{record.roll_number}</td>
                      <td>{record.name}</td>
                      <td>
                        <label>
                          <span className="visually-hidden">
                            Obtained marks for {record.name}
                          </span>
                          <input
                            type="number"
                            min="0"
                            max={maxMarks}
                            step="0.5"
                            value={record.obtained_marks}
                            onChange={(event) =>
                              updateObtained(record.student_id, event.target.value)
                            }
                            required
                          />
                        </label>
                      </td>
                      <td>
                        {record.percentage == null
                          ? "—"
                          : `${record.percentage}% · ${record.grade}`}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          {notice && <p role="status">{notice}</p>}
          <button type="submit" disabled={isSaving || roster.length === 0}>
            {isSaving ? "Saving…" : "Save marks"}
          </button>
        </form>
      )}
    </main>
  );
}
