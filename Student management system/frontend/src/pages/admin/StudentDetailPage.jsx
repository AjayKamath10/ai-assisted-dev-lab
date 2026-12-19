import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  deactivateStudent,
  getStudent,
  getStudentAttendanceSummary,
  getStudentCourses,
  getStudentMarks,
  reactivateStudent,
} from "../../api/students";
import PageHeader from "../../components/layout/PageHeader";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import ConfirmDialog from "../../components/ui/ConfirmDialog";
import EmptyState from "../../components/ui/EmptyState";
import ErrorMessage from "../../components/ui/ErrorMessage";
import Spinner from "../../components/ui/Spinner";
import Table from "../../components/ui/Table";
import { useToast } from "../../context/ToastContext";
import useFetch from "../../hooks/useFetch";
import { GRADE_VARIANTS, LOW_ATTENDANCE_THRESHOLD } from "../../utils/constants";
import { getErrorMessage } from "../../utils/errors";
import {
  capitalize,
  formatDate,
  formatFullName,
  formatMarkCell,
  formatPercentage,
} from "../../utils/formatters";

export default function StudentDetailPage() {
  const { id } = useParams();
  const { showSuccess, showError } = useToast();
  const [isConfirmOpen, setIsConfirmOpen] = useState(false);
  const [isToggling, setIsToggling] = useState(false);

  const { data, loading, error, refetch } = useFetch(
    async () => {
      const [studentRes, coursesRes, attRes, marksRes] = await Promise.all([
        getStudent(id),
        getStudentCourses(id),
        getStudentAttendanceSummary(id),
        getStudentMarks(id),
      ]);
      return {
        student: studentRes.data,
        courses: coursesRes.data || [],
        attendance: attRes.data || [],
        marks: marksRes.data || [],
      };
    },
    [id]
  );

  if (loading) return <Spinner label="Loading student details..." />;
  if (error) return <ErrorMessage message={error} onRetry={refetch} />;

  const { student, courses, attendance, marks } = data;
  const fullName = formatFullName(student);
  const isActive = student.status === "active";

  const handleToggleStatus = async () => {
    setIsToggling(true);
    try {
      if (isActive) {
        await deactivateStudent(student.id);
        showSuccess(`${fullName} deactivated`);
      } else {
        await reactivateStudent(student.id);
        showSuccess(`${fullName} reactivated`);
      }
      setIsConfirmOpen(false);
      refetch();
    } catch (err) {
      showError(getErrorMessage(err));
    } finally {
      setIsToggling(false);
    }
  };

  const courseColumns = [
    { key: "code", header: "Code", render: (row) => <span className="text-mono">{row.course?.code || row.code}</span> },
    {
      key: "title",
      header: "Course",
      render: (row) => {
        const course = row.course || row;
        return <Link to={`/courses/${course.id}`}>{course.title}</Link>;
      },
    },
    { key: "credits", header: "Credits", render: (row) => (row.course || row).credits ?? "-" },
    { key: "semester", header: "Sem", render: (row) => (row.course || row).semester ?? "-" },
  ];

  const attendanceColumns = [
    { key: "course", header: "Course", render: (row) => `${row.course.code} - ${row.course.title}` },
    { key: "classes_held", header: "Classes Held" },
    { key: "present", header: "Present" },
    {
      key: "percentage",
      header: "Attendance",
      render: (row) => {
        if (row.classes_held === 0) return "No classes yet";
        const isLow = row.is_low ?? row.percentage < LOW_ATTENDANCE_THRESHOLD;
        return (
          <div className="row">
            <span>{formatPercentage(row.percentage)}</span>
            {isLow && <Badge variant="danger">Low</Badge>}
          </div>
        );
      },
    },
  ];

  const marksColumns = [
    { key: "course", header: "Course", render: (row) => `${row.course.code} - ${row.course.title}` },
    { key: "internal_1", header: "Internal 1", render: (row) => formatMarkCell(row.marks?.internal_1) },
    { key: "internal_2", header: "Internal 2", render: (row) => formatMarkCell(row.marks?.internal_2) },
    { key: "assignment", header: "Assignment", render: (row) => formatMarkCell(row.marks?.assignment) },
    { key: "final", header: "Final", render: (row) => formatMarkCell(row.marks?.final) },
    { key: "percentage", header: "Percentage", render: (row) => formatPercentage(row.percentage) },
    {
      key: "grade",
      header: "Grade",
      render: (row) =>
        row.grade ? <Badge variant={GRADE_VARIANTS[row.grade] || "neutral"}>{row.grade}</Badge> : "-",
    },
  ];

  return (
    <div className="stack stack--lg">
      <PageHeader
        title={fullName}
        subtitle={`Roll Number: ${student.roll_number}`}
        actions={
          <>
            <Link to="/students" className="btn btn--secondary">
              All Students
            </Link>
            <Link to={`/students/${student.id}/edit`} className="btn btn--primary">
              Edit
            </Link>
            <Button
              variant={isActive ? "danger" : "primary"}
              onClick={() => setIsConfirmOpen(true)}
            >
              {isActive ? "Deactivate" : "Reactivate"}
            </Button>
          </>
        }
      />

      <section className="card" aria-labelledby="profile-heading">
        <div className="row row--between">
          <h2 id="profile-heading" className="card__title">
            Profile Information
          </h2>
          <Badge variant={isActive ? "success" : "neutral"}>
            {isActive ? "Active" : "Inactive"}
          </Badge>
        </div>
        <div className="detail-grid">
          <div>
            <p className="detail-item__label">Email</p>
            <p className="detail-item__value">{student.email}</p>
          </div>
          <div>
            <p className="detail-item__label">Department</p>
            <p className="detail-item__value">
              {student.department ? `${student.department.code} - ${student.department.name}` : "-"}
            </p>
          </div>
          <div>
            <p className="detail-item__label">Semester</p>
            <p className="detail-item__value">Semester {student.semester}</p>
          </div>
          <div>
            <p className="detail-item__label">Admission Year</p>
            <p className="detail-item__value">{student.admission_year}</p>
          </div>
          <div>
            <p className="detail-item__label">Date of Birth</p>
            <p className="detail-item__value">{formatDate(student.dob)}</p>
          </div>
          <div>
            <p className="detail-item__label">Gender</p>
            <p className="detail-item__value">{capitalize(student.gender)}</p>
          </div>
          <div>
            <p className="detail-item__label">Phone</p>
            <p className="detail-item__value">{student.phone || "-"}</p>
          </div>
          <div>
            <p className="detail-item__label">Address</p>
            <p className="detail-item__value">{student.address || "-"}</p>
          </div>
        </div>
      </section>

      <section className="stack" aria-labelledby="courses-heading">
        <h2 id="courses-heading">Enrolled Courses ({courses.length})</h2>
        {courses.length === 0 ? (
          <EmptyState title="Not enrolled in any courses yet" />
        ) : (
          <Table
            caption="Enrolled courses"
            columns={courseColumns}
            rows={courses}
            getRowKey={(row) => row.enrollment_id || row.course?.id || row.id}
          />
        )}
      </section>

      <section className="stack" aria-labelledby="attendance-heading">
        <h2 id="attendance-heading">Attendance Summary</h2>
        {attendance.length === 0 ? (
          <EmptyState title="No attendance records yet" />
        ) : (
          <Table
            caption="Attendance summary per course"
            columns={attendanceColumns}
            rows={attendance}
            getRowKey={(row) => row.course.id}
          />
        )}
      </section>

      <section className="stack" aria-labelledby="marks-heading">
        <h2 id="marks-heading">Marks &amp; Grades</h2>
        {marks.length === 0 ? (
          <EmptyState title="No marks recorded yet" />
        ) : (
          <Table
            caption="Marks and grades per course"
            columns={marksColumns}
            rows={marks}
            getRowKey={(row) => row.course.id}
          />
        )}
      </section>

      <ConfirmDialog
        isOpen={isConfirmOpen}
        title={isActive ? "Deactivate Student" : "Reactivate Student"}
        message={
          isActive
            ? `Deactivate ${fullName}? They will no longer be able to log in.`
            : `Reactivate ${fullName}? They will be able to log in again.`
        }
        confirmLabel={isActive ? "Deactivate" : "Reactivate"}
        confirmVariant={isActive ? "danger" : "primary"}
        isBusy={isToggling}
        onConfirm={handleToggleStatus}
        onCancel={() => setIsConfirmOpen(false)}
      />
    </div>
  );
}
