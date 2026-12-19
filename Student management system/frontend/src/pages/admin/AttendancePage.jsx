import { useEffect, useState } from "react";
import { getAttendanceRoster, saveAttendance } from "../../api/attendance";
import { getCourses } from "../../api/courses";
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
import { getErrorMessage } from "../../utils/errors";
import { getTodayIso } from "../../utils/formatters";
import "./AttendancePage.css";

export default function AttendancePage() {
  const { showSuccess, showError } = useToast();
  const today = getTodayIso();

  const [courseId, setCourseId] = useState("");
  const [date, setDate] = useState(today);
  const [statuses, setStatuses] = useState({});
  const [isSaving, setIsSaving] = useState(false);

  const {
    data: coursesRes,
    loading: coursesLoading,
    error: coursesError,
    refetch: refetchCourses,
  } = useFetch(() => getCourses({ per_page: 50 }), []);

  const courses = coursesRes?.data || [];

  const {
    data: rosterRes,
    loading: rosterLoading,
    error: rosterError,
    refetch: refetchRoster,
  } = useFetch(
    () => getAttendanceRoster(courseId, date),
    [courseId, date],
    { enabled: Boolean(courseId && date) }
  );

  const roster = rosterRes?.data || [];
  const hasSavedRecords = roster.some((item) => item.status !== null);

  useEffect(() => {
    const next = {};
    (rosterRes?.data || []).forEach((student) => {
      next[student.student_id] = student.status || "present";
    });
    setStatuses(next);
  }, [rosterRes]);

  const handleMarkAll = (value) => {
    const next = {};
    roster.forEach((student) => {
      next[student.student_id] = value;
    });
    setStatuses(next);
  };

  const handleStatusChange = (studentId, value) => {
    setStatuses((prev) => ({ ...prev, [studentId]: value }));
  };

  const handleSave = async () => {
    if (!courseId || !date || roster.length === 0) return;
    if (date > today) {
      showError("Attendance date cannot be in the future");
      return;
    }

    setIsSaving(true);
    try {
      const records = roster.map((student) => ({
        student_id: student.student_id,
        status: statuses[student.student_id] || "present",
      }));
      await saveAttendance({
        course_id: Number(courseId),
        date,
        records,
      });
      showSuccess("Attendance saved successfully");
      refetchRoster();
    } catch (err) {
      showError(getErrorMessage(err));
    } finally {
      setIsSaving(false);
    }
  };

  const columns = [
    {
      key: "roll_number",
      header: "Roll No",
      render: (row) => <span className="text-mono">{row.roll_number}</span>,
    },
    { key: "name", header: "Student Name" },
    {
      key: "status",
      header: "Attendance",
      render: (row) => {
        const current = statuses[row.student_id] || "present";
        return (
          <div className="attendance-radios" role="radiogroup" aria-label={`Attendance for ${row.name}`}>
            <label className="attendance-radio">
              <input
                type="radio"
                name={`att-${row.student_id}`}
                value="present"
                checked={current === "present"}
                onChange={() => handleStatusChange(row.student_id, "present")}
              />
              Present
            </label>
            <label className="attendance-radio">
              <input
                type="radio"
                name={`att-${row.student_id}`}
                value="absent"
                checked={current === "absent"}
                onChange={() => handleStatusChange(row.student_id, "absent")}
              />
              Absent
            </label>
          </div>
        );
      },
    },
  ];

  if (coursesLoading) return <Spinner label="Loading courses..." />;
  if (coursesError) return <ErrorMessage message={coursesError} onRetry={refetchCourses} />;

  return (
    <div className="stack">
      <PageHeader
        title="Attendance"
        subtitle="Select a course and date to mark attendance for active enrolled students."
      />

      <section className="card">
        <div className="attendance-controls">
          <Select
            id="attendance-course"
            label="Course"
            value={courseId}
            onChange={(e) => setCourseId(e.target.value)}
            placeholder="Select a course"
            options={courses.map((c) => ({ value: String(c.id), label: `${c.code} - ${c.title}` }))}
          />
          <Input
            id="attendance-date"
            label="Date"
            type="date"
            max={today}
            value={date}
            onChange={(e) => setDate(e.target.value)}
          />
        </div>
      </section>

      {!courseId && (
        <EmptyState
          title="Select a course"
          description="Choose a course and date above to load the student roster."
        />
      )}

      {courseId && rosterLoading && <Spinner label="Loading roster..." />}
      {courseId && !rosterLoading && rosterError && (
        <ErrorMessage message={rosterError} onRetry={refetchRoster} />
      )}

      {courseId && !rosterLoading && !rosterError && roster.length === 0 && (
        <EmptyState
          title="No active students enrolled"
          description="Enroll active students in this course before marking attendance."
        />
      )}

      {courseId && !rosterLoading && !rosterError && roster.length > 0 && (
        <div className="stack">
          <div className="row row--between">
            <div className="row">
              <Badge variant={hasSavedRecords ? "success" : "neutral"}>
                {hasSavedRecords ? "Previously saved" : "Not saved yet (default: Present)"}
              </Badge>
              <span className="text-muted">{roster.length} students</span>
            </div>
            <div className="row">
              <Button variant="secondary" size="sm" onClick={() => handleMarkAll("present")}>
                Mark all present
              </Button>
              <Button variant="secondary" size="sm" onClick={() => handleMarkAll("absent")}>
                Mark all absent
              </Button>
            </div>
          </div>

          <Table
            caption="Attendance roster"
            columns={columns}
            rows={roster}
            getRowKey={(row) => row.student_id}
          />

          <div className="row row--end">
            <Button onClick={handleSave} disabled={isSaving}>
              {isSaving ? "Saving..." : "Save Attendance"}
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}
