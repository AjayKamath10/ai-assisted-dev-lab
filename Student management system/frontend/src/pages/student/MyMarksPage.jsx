import { getMyMarks } from "../../api/me";
import PageHeader from "../../components/layout/PageHeader";
import Badge from "../../components/ui/Badge";
import EmptyState from "../../components/ui/EmptyState";
import ErrorMessage from "../../components/ui/ErrorMessage";
import Spinner from "../../components/ui/Spinner";
import Table from "../../components/ui/Table";
import useFetch from "../../hooks/useFetch";
import { GRADE_VARIANTS } from "../../utils/constants";
import { formatMarkCell, formatPercentage } from "../../utils/formatters";

export default function MyMarksPage() {
  const { data, loading, error, refetch } = useFetch(() => getMyMarks(), []);

  if (loading) return <Spinner label="Loading your marks..." />;
  if (error) return <ErrorMessage message={error} onRetry={refetch} />;

  const items = data?.data || [];

  const columns = [
    {
      key: "code",
      header: "Code",
      render: (row) => <span className="text-mono">{row.course.code}</span>,
    },
    { key: "title", header: "Course", render: (row) => row.course.title },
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
    {
      key: "grade_points",
      header: "Grade Points",
      render: (row) =>
        row.grade_points !== null && row.grade_points !== undefined ? row.grade_points : "-",
    },
  ];

  return (
    <div className="stack">
      <PageHeader
        title="My Marks & Grades"
        subtitle="Assessment scores and computed letter grades per course."
      />

      {items.length === 0 ? (
        <EmptyState
          title="No marks available yet"
          description="Your marks and grades will appear here once entered by your faculty."
        />
      ) : (
        <Table
          caption="My marks and grades"
          columns={columns}
          rows={items}
          getRowKey={(row) => row.course.id}
        />
      )}
    </div>
  );
}
