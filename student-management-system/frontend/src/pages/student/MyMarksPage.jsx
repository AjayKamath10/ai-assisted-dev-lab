import { useEffect, useState } from "react";

import { getMyMarks } from "../../api/me.js";
import { getErrorMessage } from "../../utils/errors.js";

const ASSESSMENTS = [
  ["internal_1", "Internal 1"],
  ["internal_2", "Internal 2"],
  ["assignment", "Assignment"],
  ["final", "Final"],
];

export default function MyMarksPage() {
  const [marks, setMarks] = useState([]);
  const [errorMessage, setErrorMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const controller = new AbortController();
    getMyMarks(controller.signal)
      .then(setMarks)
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
    return <p className="page-status" role="status">Loading marks…</p>;
  }
  if (errorMessage) {
    return <p className="page-shell" role="alert">{errorMessage}</p>;
  }

  return (
    <main className="page-shell">
      <h1>My marks</h1>
      {marks.length === 0 ? (
        <p>No courses available.</p>
      ) : (
        <div className="students-table-wrap">
          <table className="students-table">
            <caption className="visually-hidden">Marks and grades by course</caption>
            <thead>
              <tr>
                <th scope="col">Course</th>
                {ASSESSMENTS.map(([key, label]) => (
                  <th scope="col" key={key}>{label}</th>
                ))}
                <th scope="col">Percentage</th>
                <th scope="col">Grade</th>
              </tr>
            </thead>
            <tbody>
              {marks.map((item) => (
                <tr key={item.course.id}>
                  <td>{item.course.code} — {item.course.title}</td>
                  {ASSESSMENTS.map(([key]) => {
                    const mark = item.marks[key];
                    return (
                      <td key={key}>
                        {mark ? `${mark.obtained}/${mark.max}` : "—"}
                      </td>
                    );
                  })}
                  <td>{item.percentage == null ? "—" : `${item.percentage}%`}</td>
                  <td>{item.grade || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </main>
  );
}
