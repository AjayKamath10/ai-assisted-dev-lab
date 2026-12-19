import { useEffect, useState } from "react";
import { getCourses } from "../../api/courses";
import { getCourseMarks, saveMarks } from "../../api/marks";
import PageHeader from "../../components/layout/PageHeader";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import EmptyState from "../../components/ui/EmptyState";
import ErrorMessage from "../../components/ui/ErrorMessage";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import Spinner from "../../components/ui/Spinner";
import Table from "../../components/ui/Table";
import { useToast } from "../../context/ToastContext";
import useFetch from "../../hooks/useFetch";
import { EXAM_TYPES, GRADE_VARIANTS } from "../../utils/constants";
import { getErrorMessage, getFieldErrors } from "../../utils/errors";
import { formatPercentage } from "../../utils/formatters";
import { validateMaxMarks, validateObtainedMarks } from "../../utils/validators";
import "./MarksPage.css";

function getDefaultMaxMarks(examType) {
  return examType === "final" ? "100" : "25";
}

export default function MarksPage() {
  const { showSuccess, showError } = useToast();

  const [courseId, setCourseId] = useState("");
  const [examType, setExamType] = useState("internal_1");
  const [maxMarks, setMaxMarks] = useState("25");
  const [entries, setEntries] = useState({});
  const [maxMarksError, setMaxMarksError] = useState("");
  const [rowErrors, setRowErrors] = useState({});
  const [isSaving, setIsSaving] = useState(false);

  const {
    data: coursesRes,
    loading: coursesLoading,
    error: coursesError,
    refetch: refetchCourses,
  } = useFetch(() => getCourses({ per_page: 50 }), []);

  const courses = coursesRes?.data || [];

  const {
    data: marksRes,
    loading: marksLoading,
    error: marksError,
    refetch: refetchMarks,
  } = useFetch(
    () => getCourseMarks(courseId),
    [courseId],
    { enabled: Boolean(courseId) }
  );

  const roster = marksRes?.data || [];

  useEffect(() => {
    const list = marksRes?.data || [];
    const nextEntries = {};
    let existingMax = null;

    list.forEach((student) => {
      const entry = student.marks?.[examType];
      if (entry) {
        nextEntries[student.student_id] = String(entry.obtained);
        if (existingMax === null && entry.max !== undefined && entry.max !== null) {
          existingMax = String(entry.max);
        }
      } else {
        nextEntries[student.student_id] = "";
      }
    });

    setEntries(nextEntries);
    setMaxMarks(existingMax ?? getDefaultMaxMarks(examType));
    setMaxMarksError("");
    setRowErrors({});
  }, [marksRes, examType]);

  const handleEntryChange = (studentId, value) => {
    setEntries((prev) => ({ ...prev, [studentId]: value }));
    if (rowErrors[studentId]) {
      setRowErrors((prev) => ({ ...prev, [studentId]: "" }));
    }
  };

  const handleSave = async () => {
    const maxErr = validateMaxMarks(maxMarks);
    setMaxMarksError(maxErr);
    if (maxErr) return;

    const maxNum = Number(maxMarks);
    const nextRowErrors = {};
    const records = [];

    roster.forEach((student) => {
      const raw = entries[student.student_id];
      if (raw === "" || raw === undefined) return;
      const err = validateObtainedMarks(raw, maxNum);
      if (err) {
        nextRowErrors[student.student_id] = err;
      } else {
        records.push({
          student_id: student.student_id,
          obtained_marks: Number(raw),
        });
      }
    });

    if (Object.keys(nextRowErrors).length > 0) {
      setRowErrors(nextRowErrors);
      return;
    }

    if (records.length === 0) {
      showError("Enter marks for at least one student before saving.");
      return;
    }

    setIsSaving(true);
    try {
      await saveMarks({
        course_id: Number(courseId),
        exam_type: examType,
        max_marks: maxNum,
        records,
      });
      showSuccess("Marks saved successfully");
      refetchMarks();
    } catch (err) {
      const fieldErrors = getFieldErrors(err);
      if (fieldErrors.max_marks) {
        setMaxMarksError(fieldErrors.max_marks);
      }
      const mappedRows = {};
      Object.entries(fieldErrors).forEach(([key, msg]) => {
        const match = key.match(/^records\.(\d+)\.obtained_marks$/);
        if (match) {
          const idx = Number(match[1]);
          const rec = records[idx];
          if (rec) mappedRows[rec.student_id] = msg;
        }
      });
      if (Object.keys(mappedRows).length > 0) {
        setRowErrors(mappedRows);
      } else if (!fieldErrors.max_marks) {
        showError(getErrorMessage(err));
      }
    } finally {
      setIsSaving(false);
    }
  };

  const examLabel = EXAM_TYPES.find((item) => item.value === examType)?.label || examType;

  const columns = [
    {
      key: "roll_number",
      header: "Roll No",
      render: (row) => <span className="text-mono">{row.roll_number}</span>,
    },
    { key: "name", header: "Student Name" },
    {
      key: "obtained",
      header: `${examLabel} (out of ${maxMarks || "-"})`,
      render: (row) => (
        <div className="marks-input-cell">
          <Input
            id={`marks-${row.student_id}`}
            aria-label={`Marks for ${row.name}`}
            type="number"
            step="0.5"
            min={0}
            max={maxMarks || 100}
            value={entries[row.student_id] ?? ""}
            onChange={(e) => handleEntryChange(row.student_id, e.target.value)}
            error={rowErrors[row.student_id]}
            placeholder="-"
          />
        </div>
      ),
    },
    {
      key: "percentage",
      header: "Overall %",
      render: (row) => formatPercentage(row.percentage),
    },
    {
      key: "grade",
      header: "Grade",
      render: (row) =>
        row.grade ? <Badge variant={GRADE_VARIANTS[row.grade] || "neutral"}>{row.grade}</Badge> : "-",
    },
  ];

  if (coursesLoading) return <Spinner label="Loading courses..." />;
  if (coursesError) return <ErrorMessage message={coursesError} onRetry={refetchCourses} />;

  return (
    <div className="stack">
      <PageHeader
        title="Marks & Grades"
        subtitle="Select a course and assessment type to enter or update student marks."
      />

      <section className="card">
        <div className="marks-controls">
          <Select
            id="marks-course"
            label="Course"
            value={courseId}
            onChange={(e) => setCourseId(e.target.value)}
            placeholder="Select a course"
            options={courses.map((c) => ({ value: String(c.id), label: `${c.code} - ${c.title}` }))}
          />
          <Select
            id="marks-exam-type"
            label="Assessment Type"
            value={examType}
            onChange={(e) => setExamType(e.target.value)}
            options={EXAM_TYPES}
          />
          <Input
            id="marks-max"
            label="Max Marks (1-100)"
            type="number"
            min={1}
            max={100}
            value={maxMarks}
            onChange={(e) => {
              setMaxMarks(e.target.value);
              if (maxMarksError) setMaxMarksError("");
            }}
            error={maxMarksError}
          />
        </div>
      </section>

      {!courseId && (
        <EmptyState
          title="Select a course"
          description="Choose a course above to enter marks and view computed grades."
        />
      )}

      {courseId && marksLoading && <Spinner label="Loading marks..." />}
      {courseId && !marksLoading && marksError && (
        <ErrorMessage message={marksError} onRetry={refetchMarks} />
      )}

      {courseId && !marksLoading && !marksError && roster.length === 0 && (
        <EmptyState
          title="No active students enrolled"
          description="Enroll active students in this course before entering marks."
        />
      )}

      {courseId && !marksLoading && !marksError && roster.length > 0 && (
        <div className="stack">
          <Table
            caption="Course marks entry"
            columns={columns}
            rows={roster}
            getRowKey={(row) => row.student_id}
          />
          <div className="row row--end">
            <Button onClick={handleSave} disabled={isSaving}>
              {isSaving ? "Saving..." : `Save ${examLabel} Marks`}
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}
