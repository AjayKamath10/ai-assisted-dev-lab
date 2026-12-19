import { getMyAttendance } from "../../api/me";
import PageHeader from "../../components/layout/PageHeader";
import Badge from "../../components/ui/Badge";
import EmptyState from "../../components/ui/EmptyState";
import ErrorMessage from "../../components/ui/ErrorMessage";
import Spinner from "../../components/ui/Spinner";
import Table from "../../components/ui/Table";
import useFetch from "../../hooks/useFetch";
import { LOW_ATTENDANCE_THRESHOLD } from "../../utils/constants";
import { formatPercentage } from "../../utils/formatters";

export default function MyAttendancePage() {
  const { data, loading, error, refetch } = useFetch(() => getMyAttendance(), []);

  if (loading) return <Spinner label="Loading your attendance..." />;
  if (error) return <ErrorMessage message={error} onRetry={refetch} />;

  const items = data?.data || [];

  const columns = [
    {
      key: "code",
      header: "Code",
      render: (row) => <span className="text-mono">{row.course.code}</span>,
    },
    { key: "title", header: "Course", render: (row) => row.course.title },
    { key: "classes_held", header: "Classes Held" },
    { key: "present", header: "Present" },
    {
      key: "percentage",
      header: "Attendance",
      render: (row) => {
        if (row.classes_held === 0) {
          return "No classes yet";
        }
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

  return (
    <div className="stack">
      <PageHeader
        title="My Attendance"
        subtitle="Attendance below 75% is flagged as Low."
      />

      {items.length === 0 ? (
        <EmptyState
          title="No attendance records yet"
          description="Attendance summaries appear here once you are enrolled in courses."
        />
      ) : (
        <Table
          caption="My attendance summary"
          columns={columns}
          rows={items}
          getRowKey={(row) => row.course.id}
        />
      )}
    </div>
  );
}
