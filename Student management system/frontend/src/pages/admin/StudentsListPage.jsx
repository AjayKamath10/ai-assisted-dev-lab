import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getDepartments } from "../../api/departments";
import { deactivateStudent, getStudents, reactivateStudent } from "../../api/students";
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
import { SEMESTERS, STUDENT_STATUSES } from "../../utils/constants";
import { getErrorMessage } from "../../utils/errors";
import { formatFullName } from "../../utils/formatters";

export default function StudentsListPage() {
  const { showSuccess, showError } = useToast();
  const [query, setQuery] = useState("");
  const [departmentId, setDepartmentId] = useState("");
  const [semester, setSemester] = useState("");
  const [status, setStatus] = useState("");
  const [page, setPage] = useState(1);
  const [confirmTarget, setConfirmTarget] = useState(null);
  const [isToggling, setIsToggling] = useState(false);

  const debouncedQuery = useDebounce(query, 300);

  useEffect(() => {
    setPage(1);
  }, [debouncedQuery, departmentId, semester, status]);

  const { data: deptRes } = useFetch(() => getDepartments(), []);
  const departments = deptRes?.data || [];

  const { data, loading, error, refetch } = useFetch(
    () =>
      getStudents({
        q: debouncedQuery.trim(),
        department_id: departmentId,
        semester,
        status,
        page,
        per_page: 10,
      }),
    [debouncedQuery, departmentId, semester, status, page]
  );

  const students = data?.data || [];
  const meta = data?.meta || { page: 1, pages: 1, total: 0 };
  const hasFilters = Boolean(query || departmentId || semester || status);

  const handleClearFilters = () => {
    setQuery("");
    setDepartmentId("");
    setSemester("");
    setStatus("");
    setPage(1);
  };

  const handleConfirmToggle = async () => {
    if (!confirmTarget) return;
    setIsToggling(true);
    try {
      if (confirmTarget.status === "active") {
        await deactivateStudent(confirmTarget.id);
        showSuccess(`${formatFullName(confirmTarget)} deactivated`);
      } else {
        await reactivateStudent(confirmTarget.id);
        showSuccess(`${formatFullName(confirmTarget)} reactivated`);
      }
      setConfirmTarget(null);
      refetch();
    } catch (err) {
      showError(getErrorMessage(err));
    } finally {
      setIsToggling(false);
    }
  };

  const columns = [
    {
      key: "roll_number",
      header: "Roll No",
      render: (s) => <span className="text-mono">{s.roll_number}</span>,
    },
    {
      key: "name",
      header: "Name",
      render: (s) => <Link to={`/students/${s.id}`}>{formatFullName(s)}</Link>,
    },
    { key: "email", header: "Email" },
    {
      key: "department",
      header: "Dept",
      render: (s) => s.department?.code || "-",
    },
    { key: "semester", header: "Sem" },
    {
      key: "status",
      header: "Status",
      render: (s) => (
        <Badge variant={s.status === "active" ? "success" : "neutral"}>
          {s.status === "active" ? "Active" : "Inactive"}
        </Badge>
      ),
    },
    {
      key: "actions",
      header: "Actions",
      render: (s) => (
        <div className="data-table__actions">
          <Link to={`/students/${s.id}`} className="btn btn--secondary btn--sm">
            View
          </Link>
          <Link to={`/students/${s.id}/edit`} className="btn btn--secondary btn--sm">
            Edit
          </Link>
          <Button
            variant={s.status === "active" ? "danger" : "primary"}
            size="sm"
            onClick={() => setConfirmTarget(s)}
          >
            {s.status === "active" ? "Deactivate" : "Reactivate"}
          </Button>
        </div>
      ),
    },
  ];

  const isDeactivating = confirmTarget?.status === "active";
  const targetName = confirmTarget ? formatFullName(confirmTarget) : "";

  return (
    <div className="stack">
      <PageHeader
        title="Students"
        subtitle="Search, filter, and manage student records."
        actions={
          <Link to="/students/new" className="btn btn--primary">
            Add Student
          </Link>
        }
      />

      <section className="card" aria-label="Search and filter students">
        <div className="filter-bar">
          <Input
            id="student-search"
            label="Search"
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Name, roll number, or email"
          />
          <Select
            id="student-dept-filter"
            label="Department"
            value={departmentId}
            onChange={(e) => setDepartmentId(e.target.value)}
            placeholder="All departments"
            options={departments.map((d) => ({ value: String(d.id), label: `${d.code} - ${d.name}` }))}
          />
          <Select
            id="student-sem-filter"
            label="Semester"
            value={semester}
            onChange={(e) => setSemester(e.target.value)}
            placeholder="All semesters"
            options={SEMESTERS.map((s) => ({ value: String(s), label: `Semester ${s}` }))}
          />
          <Select
            id="student-status-filter"
            label="Status"
            value={status}
            onChange={(e) => setStatus(e.target.value)}
            placeholder="All statuses"
            options={STUDENT_STATUSES}
          />
          <Button variant="secondary" onClick={handleClearFilters} disabled={!hasFilters}>
            Clear filters
          </Button>
        </div>
      </section>

      {loading && <Spinner label="Loading students..." />}
      {!loading && error && <ErrorMessage message={error} onRetry={refetch} />}
      {!loading && !error && students.length === 0 && (
        <EmptyState
          title={hasFilters ? "No students match your search" : "No students yet"}
          description={
            hasFilters
              ? "Try adjusting your search or clearing the filters."
              : "Add your first student to get started."
          }
          action={
            hasFilters ? (
              <Button variant="secondary" onClick={handleClearFilters}>
                Clear filters
              </Button>
            ) : (
              <Link to="/students/new" className="btn btn--primary">
                Add Student
              </Link>
            )
          }
        />
      )}
      {!loading && !error && students.length > 0 && (
        <>
          <Table
            caption="Students list"
            columns={columns}
            rows={students}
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
        isOpen={Boolean(confirmTarget)}
        title={isDeactivating ? "Deactivate Student" : "Reactivate Student"}
        message={
          isDeactivating
            ? `Deactivate ${targetName}? They will no longer be able to log in.`
            : `Reactivate ${targetName}? They will be able to log in again.`
        }
        confirmLabel={isDeactivating ? "Deactivate" : "Reactivate"}
        confirmVariant={isDeactivating ? "danger" : "primary"}
        isBusy={isToggling}
        onConfirm={handleConfirmToggle}
        onCancel={() => setConfirmTarget(null)}
      />
    </div>
  );
}
