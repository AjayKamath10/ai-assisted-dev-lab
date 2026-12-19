import { Link } from "react-router-dom";
import { getDashboardStats } from "../../api/dashboard";
import PageHeader from "../../components/layout/PageHeader";
import EmptyState from "../../components/ui/EmptyState";
import ErrorMessage from "../../components/ui/ErrorMessage";
import Spinner from "../../components/ui/Spinner";
import StatCard from "../../components/ui/StatCard";
import Table from "../../components/ui/Table";
import useFetch from "../../hooks/useFetch";
import { formatDate } from "../../utils/formatters";
import "./DashboardPage.css";

export default function DashboardPage() {
  const { data, loading, error, refetch } = useFetch(() => getDashboardStats(), []);

  if (loading) return <Spinner label="Loading dashboard..." />;
  if (error) return <ErrorMessage message={error} onRetry={refetch} />;

  const stats = data?.data || {};
  const byDepartment = stats.students_by_department || [];
  const recentStudents = stats.recent_students || [];
  const maxDeptCount = Math.max(1, ...byDepartment.map((d) => d.count || 0));

  const recentColumns = [
    { key: "roll_number", header: "Roll No", render: (s) => <span className="text-mono">{s.roll_number}</span> },
    {
      key: "name",
      header: "Name",
      render: (s) => <Link to={`/students/${s.id}`}>{s.name}</Link>,
    },
    { key: "department_code", header: "Dept" },
    { key: "created_at", header: "Added", render: (s) => formatDate(s.created_at) },
  ];

  return (
    <div className="stack stack--lg">
      <PageHeader
        title="Dashboard"
        subtitle="Overview of active students, courses, enrollments, and departments."
        actions={
          <>
            <Link to="/students/new" className="btn btn--primary">
              Add Student
            </Link>
            <Link to="/courses/new" className="btn btn--secondary">
              Add Course
            </Link>
          </>
        }
      />

      <section className="stats-grid" aria-label="Key metrics">
        <StatCard label="Active Students" value={stats.total_students ?? 0} />
        <StatCard label="Courses" value={stats.total_courses ?? 0} />
        <StatCard label="Enrollments" value={stats.total_enrollments ?? 0} />
        <StatCard label="Departments" value={stats.total_departments ?? 0} />
      </section>

      <div className="dashboard-panels">
        <section className="card" aria-labelledby="dept-bars-heading">
          <h2 id="dept-bars-heading" className="card__title">
            Students by Department
          </h2>
          {byDepartment.length === 0 ? (
            <EmptyState title="No department data yet" />
          ) : (
            <div className="dept-bars">
              {byDepartment.map((dept) => {
                const widthPct = Math.round(((dept.count || 0) / maxDeptCount) * 100);
                return (
                  <div key={dept.code} className="dept-bar__row">
                    <div className="dept-bar__meta">
                      <span className="dept-bar__code">{dept.code}</span>
                      <span className="text-muted">{dept.count} students</span>
                    </div>
                    <div className="dept-bar__track" aria-hidden="true">
                      <div className="dept-bar__fill" style={{ width: `${widthPct}%` }} />
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </section>

        <section className="card" aria-labelledby="recent-students-heading">
          <div className="row row--between">
            <h2 id="recent-students-heading" className="card__title">
              Recently Added Students
            </h2>
            <Link to="/students" className="text-muted">
              View all
            </Link>
          </div>
          {recentStudents.length === 0 ? (
            <EmptyState title="No students added yet" />
          ) : (
            <Table
              caption="Recently added students"
              columns={recentColumns}
              rows={recentStudents}
              getRowKey={(row) => row.id}
            />
          )}
        </section>
      </div>
    </div>
  );
}
