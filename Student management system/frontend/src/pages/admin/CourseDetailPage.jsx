import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { deleteCourse, getCourse, getCourseStudents } from "../../api/courses";
import { enrollStudent, unenrollStudent } from "../../api/enrollments";
import { getStudents } from "../../api/students";
import PageHeader from "../../components/layout/PageHeader";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import ConfirmDialog from "../../components/ui/ConfirmDialog";
import EmptyState from "../../components/ui/EmptyState";
import ErrorMessage from "../../components/ui/ErrorMessage";
import Input from "../../components/ui/Input";
import Select from "../../components/ui/Select";
import Spinner from "../../components/ui/Spinner";
import Table from "../../components/ui/Table";
import { useToast } from "../../context/ToastContext";
import useDebounce from "../../hooks/useDebounce";
import useFetch from "../../hooks/useFetch";
import { getErrorMessage } from "../../utils/errors";
import { formatFullName } from "../../utils/formatters";
import "./CourseDetailPage.css";

export default function CourseDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { showSuccess, showError } = useToast();

  const [studentSearch, setStudentSearch] = useState("");
  const [selectedStudentId, setSelectedStudentId] = useState("");
  const [isEnrolling, setIsEnrolling] = useState(false);
  const [unenrollTarget, setUnenrollTarget] = useState(null);
  const [isUnenrolling, setIsUnenrolling] = useState(false);
  const [isDeleteOpen, setIsDeleteOpen] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  const debouncedSearch = useDebounce(studentSearch, 300);

  const { data, loading, error, refetch } = useFetch(
    async () => {
      const [courseRes, enrolledRes] = await Promise.all([
        getCourse(id),
        getCourseStudents(id),
      ]);
      return {
        course: courseRes.data,
        enrolled: enrolledRes.data || [],
      };
    },
    [id]
  );

  const { data: activeStudentsRes } = useFetch(
    () =>
      getStudents({
        status: "active",
        q: debouncedSearch.trim(),
        per_page: 50,
      }),
    [debouncedSearch]
  );

  if (loading) return <Spinner label="Loading course details..." />;
  if (error) return <ErrorMessage message={error} onRetry={refetch} />;

  const { course, enrolled } = data;
  const enrolledIds = new Set(enrolled.map((item) => item.student.id));
  const activeStudents = (activeStudentsRes?.data || []).filter(
    (s) => s.status === "active" && !enrolledIds.has(s.id)
  );

  const handleEnroll = async (event) => {
    event.preventDefault();
    if (!selectedStudentId) return;
    setIsEnrolling(true);
    try {
      await enrollStudent({
        student_id: Number(selectedStudentId),
        course_id: Number(id),
      });
      showSuccess("Student enrolled successfully");
      setSelectedStudentId("");
      refetch();
    } catch (err) {
      showError(getErrorMessage(err));
    } finally {
      setIsEnrolling(false);
    }
  };

  const handleConfirmUnenroll = async () => {
    if (!unenrollTarget) return;
    setIsUnenrolling(true);
    try {
      await unenrollStudent(unenrollTarget.enrollment_id);
      showSuccess(`${formatFullName(unenrollTarget.student)} unenrolled`);
      setUnenrollTarget(null);
      refetch();
    } catch (err) {
      showError(getErrorMessage(err));
    } finally {
      setIsUnenrolling(false);
    }
  };

  const handleConfirmDelete = async () => {
    setIsDeleting(true);
    try {
      await deleteCourse(course.id);
      showSuccess(`Course ${course.code} deleted`);
      navigate("/courses", { replace: true });
    } catch (err) {
      showError(getErrorMessage(err));
      setIsDeleteOpen(false);
    } finally {
      setIsDeleting(false);
    }
  };

  const columns = [
    {
      key: "roll_number",
      header: "Roll No",
      render: (row) => <span className="text-mono">{row.student.roll_number}</span>,
    },
    {
      key: "name",
      header: "Student Name",
      render: (row) => (
        <Link to={`/students/${row.student.id}`}>{formatFullName(row.student)}</Link>
      ),
    },
    {
      key: "actions",
      header: "Actions",
      render: (row) => (
        <div className="data-table__actions">
          <Link to={`/students/${row.student.id}`} className="btn btn--secondary btn--sm">
            Profile
          </Link>
          <Button variant="danger" size="sm" onClick={() => setUnenrollTarget(row)}>
            Unenroll
          </Button>
        </div>
      ),
    },
  ];

  return (
    <div className="stack stack--lg">
      <PageHeader
        title={`${course.code} - ${course.title}`}
        subtitle={course.department ? `${course.department.code} - ${course.department.name}` : ""}
        actions={
          <>
            <Link to="/courses" className="btn btn--secondary">
              All Courses
            </Link>
            <Link to={`/courses/${course.id}/edit`} className="btn btn--primary">
              Edit
            </Link>
            <Button variant="danger" onClick={() => setIsDeleteOpen(true)}>
              Delete
            </Button>
          </>
        }
      />

      <section className="card" aria-labelledby="course-info-heading">
        <div className="row row--between">
          <h2 id="course-info-heading" className="card__title">
            Course Details
          </h2>
          <Badge variant="primary">{course.enrollment_count ?? enrolled.length} enrolled</Badge>
        </div>
        <div className="detail-grid">
          <div>
            <p className="detail-item__label">Course Code</p>
            <p className="detail-item__value text-mono">{course.code}</p>
          </div>
          <div>
            <p className="detail-item__label">Credits</p>
            <p className="detail-item__value">{course.credits}</p>
          </div>
          <div>
            <p className="detail-item__label">Semester</p>
            <p className="detail-item__value">Semester {course.semester}</p>
          </div>
          <div>
            <p className="detail-item__label">Description</p>
            <p className="detail-item__value">{course.description || "-"}</p>
          </div>
        </div>
      </section>

      <section className="card" aria-labelledby="enroll-heading">
        <h2 id="enroll-heading" className="card__title">
          Enroll a Student
        </h2>
        <form className="enroll-bar" onSubmit={handleEnroll}>
          <Input
            id="enroll-student-search"
            label="Filter active students"
            type="search"
            value={studentSearch}
            onChange={(e) => setStudentSearch(e.target.value)}
            placeholder="Search by name or roll no"
          />
          <Select
            id="enroll-student-select"
            label="Select active student"
            value={selectedStudentId}
            onChange={(e) => setSelectedStudentId(e.target.value)}
            placeholder={
              activeStudents.length === 0
                ? "No eligible active students found"
                : "Choose a student..."
            }
            options={activeStudents.map((s) => ({
              value: String(s.id),
              label: `${s.roll_number} - ${formatFullName(s)}`,
            }))}
          />
          <Button type="submit" disabled={!selectedStudentId || isEnrolling}>
            {isEnrolling ? "Enrolling..." : "Enroll"}
          </Button>
        </form>
      </section>

      <section className="stack" aria-labelledby="enrolled-students-heading">
        <h2 id="enrolled-students-heading">Enrolled Students ({enrolled.length})</h2>
        {enrolled.length === 0 ? (
          <EmptyState
            title="No students enrolled yet"
            description="Use the form above to enroll active students in this course."
          />
        ) : (
          <Table
            caption="Enrolled students"
            columns={columns}
            rows={enrolled}
            getRowKey={(row) => row.enrollment_id}
          />
        )}
      </section>

      <ConfirmDialog
        isOpen={Boolean(unenrollTarget)}
        title="Unenroll Student"
        message={
          unenrollTarget
            ? `Unenroll ${formatFullName(unenrollTarget.student)} from ${course.code}? Their attendance and marks for this course will also be deleted.`
            : ""
        }
        confirmLabel="Unenroll"
        confirmVariant="danger"
        isBusy={isUnenrolling}
        onConfirm={handleConfirmUnenroll}
        onCancel={() => setUnenrollTarget(null)}
      />

      <ConfirmDialog
        isOpen={isDeleteOpen}
        title="Delete Course"
        message={`Delete ${course.code} (${course.title})? Courses with enrolled students cannot be deleted.`}
        confirmLabel="Delete"
        confirmVariant="danger"
        isBusy={isDeleting}
        onConfirm={handleConfirmDelete}
        onCancel={() => setIsDeleteOpen(false)}
      />
    </div>
  );
}
