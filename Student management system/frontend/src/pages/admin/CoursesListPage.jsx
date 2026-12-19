import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { deleteCourse, getCourses } from "../../api/courses";
import { getDepartments } from "../../api/departments";
import PageHeader from "../../components/layout/PageHeader";
import Badge from "../../components/ui/Badge";
import Button from "../../components/ui/Button";
import ConfirmDialog from "../../components/ui/ConfirmDialog";
import EmptyState from "../../components/ui/EmptyState";
import ErrorMessage from "../../components/ui/ErrorMessage";
import Input from "../../components/ui/Input";
import Pagination from "../../components/ui/Pagination";
import Select from "../../components/ui/Select";
import Spinner from "../../components/ui/Spinner";
import Table from "../../components/ui/Table";
import { useToast } from "../../context/ToastContext";
import useDebounce from "../../hooks/useDebounce";
import useFetch from "../../hooks/useFetch";
import { SEMESTERS } from "../../utils/constants";
import { getErrorMessage } from "../../utils/errors";

export default function CoursesListPage() {
  const { showSuccess, showError } = useToast();
  const [query, setQuery] = useState("");
  const [departmentId, setDepartmentId] = useState("");
  const [semester, setSemester] = useState("");
  const [page, setPage] = useState(1);
  const [deleteTarget, setDeleteTarget] = useState(null);
  const [isDeleting, setIsDeleting] = useState(false);

  const debouncedQuery = useDebounce(query, 300);

  useEffect(() => {
    setPage(1);
  }, [debouncedQuery, departmentId, semester]);

  const { data: deptRes } = useFetch(() => getDepartments(), []);
  const departments = deptRes?.data || [];

  const { data, loading, error, refetch } = useFetch(
    () =>
      getCourses({
        q: debouncedQuery.trim(),
        department_id: departmentId,
        semester,
        page,
        per_page: 10,
      }),
    [debouncedQuery, departmentId, semester, page]
  );

  const courses = data?.data || [];
  const meta = data?.meta || { page: 1, pages: 1, total: 0 };
  const hasFilters = Boolean(query || departmentId || semester);

  const handleClearFilters = () => {
    setQuery("");
    setDepartmentId("");
    setSemester("");
    setPage(1);
  };

  const handleConfirmDelete = async () => {
    if (!deleteTarget) return;
    setIsDeleting(true);
    try {
      await deleteCourse(deleteTarget.id);
      showSuccess(`Course ${deleteTarget.code} deleted`);
      setDeleteTarget(null);
      refetch();
    } catch (err) {
      showError(getErrorMessage(err));
      setDeleteTarget(null);
    } finally {
      setIsDeleting(false);
    }
  };

  const columns = [
    { key: "code", header: "Code", render: (c) => <span className="text-mono">{c.code}</span> },
    {
      key: "title",
      header: "Title",
      render: (c) => <Link to={`/courses/${c.id}`}>{c.title}</Link>,
    },
    { key: "department", header: "Dept", render: (c) => c.department?.code || "-" },
    { key: "semester", header: "Sem" },
    { key: "credits", header: "Credits" },
    {
      key: "enrollment_count",
      header: "Enrolled",
      render: (c) => <Badge variant="primary">{c.enrollment_count ?? 0}</Badge>,
    },
    {
      key: "actions",
      header: "Actions",
      render: (c) => (
        <div className="data-table__actions">
          <Link to={`/courses/${c.id}`} className="btn btn--secondary btn--sm">
            View
          </Link>
          <Link to={`/courses/${c.id}/edit`} className="btn btn--secondary btn--sm">
            Edit
          </Link>
          <Button variant="danger" size="sm" onClick={() => setDeleteTarget(c)}>
            Delete
          </Button>
        </div>
      ),
    },
  ];

  return (
    <div className="stack">
      <PageHeader
        title="Courses"
        subtitle="Manage courses and view enrollment counts."
        actions={
          <Link to="/courses/new" className="btn btn--primary">
            Add Course
          </Link>
        }
      />

      <section className="card" aria-label="Search and filter courses">
        <div className="filter-bar filter-bar--courses">
          <Input
            id="course-search"
            label="Search"
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Course code or title"
          />
          <Select
            id="course-dept-filter"
            label="Department"
            value={departmentId}
            onChange={(e) => setDepartmentId(e.target.value)}
            placeholder="All departments"
            options={departments.map((d) => ({ value: String(d.id), label: `${d.code} - ${d.name}` }))}
          />
          <Select
            id="course-sem-filter"
            label="Semester"
            value={semester}
            onChange={(e) => setSemester(e.target.value)}
            placeholder="All semesters"
            options={SEMESTERS.map((s) => ({ value: String(s), label: `Semester ${s}` }))}
          />
          <Button variant="secondary" onClick={handleClearFilters} disabled={!hasFilters}>
            Clear filters
          </Button>
        </div>
      </section>

      {loading && <Spinner label="Loading courses..." />}
      {!loading && error && <ErrorMessage message={error} onRetry={refetch} />}
      {!loading && !error && courses.length === 0 && (
        <EmptyState
          title={hasFilters ? "No courses match your search" : "No courses yet"}
          description={
            hasFilters
              ? "Try adjusting your search or clearing the filters."
              : "Add your first course to get started."
          }
          action={
            hasFilters ? (
              <Button variant="secondary" onClick={handleClearFilters}>
                Clear filters
              </Button>
            ) : (
              <Link to="/courses/new" className="btn btn--primary">
                Add Course
              </Link>
            )
          }
        />
      )}
      {!loading && !error && courses.length > 0 && (
        <>
          <Table
            caption="Courses list"
            columns={columns}
            rows={courses}
            getRowKey={(row) => row.id}
          />
          <Pagination
            page={meta.page}
            pages={meta.pages}
            total={meta.total}
            onPageChange={setPage}
          />
        </>
      )}

      <ConfirmDialog
        isOpen={Boolean(deleteTarget)}
        title="Delete Course"
        message={
          deleteTarget
            ? `Delete ${deleteTarget.code} (${deleteTarget.title})? This action cannot be undone.`
            : ""
        }
        confirmLabel="Delete"
        confirmVariant="danger"
        isBusy={isDeleting}
        onConfirm={handleConfirmDelete}
        onCancel={() => setDeleteTarget(null)}
      />
    </div>
  );
}
