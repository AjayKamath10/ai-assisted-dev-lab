import { getMyCourses } from "../../api/me";
import PageHeader from "../../components/layout/PageHeader";
import EmptyState from "../../components/ui/EmptyState";
import ErrorMessage from "../../components/ui/ErrorMessage";
import Spinner from "../../components/ui/Spinner";
import Table from "../../components/ui/Table";
import useFetch from "../../hooks/useFetch";

export default function MyCoursesPage() {
  const { data, loading, error, refetch } = useFetch(() => getMyCourses(), []);

  if (loading) return <Spinner label="Loading your courses..." />;
  if (error) return <ErrorMessage message={error} onRetry={refetch} />;

  const items = data?.data || [];

  const columns = [
    {
      key: "code",
      header: "Code",
      render: (row) => <span className="text-mono">{row.course?.code || "-"}</span>,
    },
    { key: "title", header: "Course Title", render: (row) => row.course?.title || "-" },
    {
      key: "department",
      header: "Department",
      render: (row) => row.course?.department?.code || "-",
    },
    { key: "semester", header: "Semester", render: (row) => row.course?.semester ?? "-" },
    { key: "credits", header: "Credits", render: (row) => row.course?.credits ?? "-" },
  ];

  return (
    <div className="stack">
      <PageHeader title="My Courses" subtitle="Courses you are currently enrolled in." />

      {items.length === 0 ? (
        <EmptyState
          title="No enrolled courses yet"
          description="Your courses will appear here once the admin enrolls you."
        />
      ) : (
        <Table
          caption="My enrolled courses"
          columns={columns}
          rows={items}
          getRowKey={(row) => row.enrollment_id || row.course?.id}
        />
      )}
    </div>
  );
}
