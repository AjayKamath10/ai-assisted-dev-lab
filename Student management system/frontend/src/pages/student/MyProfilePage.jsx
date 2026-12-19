import { getMyProfile } from "../../api/me";
import PageHeader from "../../components/layout/PageHeader";
import Badge from "../../components/ui/Badge";
import ErrorMessage from "../../components/ui/ErrorMessage";
import Spinner from "../../components/ui/Spinner";
import useFetch from "../../hooks/useFetch";
import { capitalize, formatDate, formatFullName } from "../../utils/formatters";

export default function MyProfilePage() {
  const { data, loading, error, refetch } = useFetch(() => getMyProfile(), []);

  if (loading) return <Spinner label="Loading your profile..." />;
  if (error) return <ErrorMessage message={error} onRetry={refetch} />;

  const profile = data?.data || {};
  const isActive = profile.status === "active";

  return (
    <div className="stack">
      <PageHeader
        title="My Profile"
        subtitle="Your student record (read-only). Contact the college office for updates."
      />

      <section className="card" aria-labelledby="my-profile-heading">
        <div className="row row--between">
          <h2 id="my-profile-heading" className="card__title">
            {formatFullName(profile)}
          </h2>
          <Badge variant={isActive ? "success" : "neutral"}>
            {isActive ? "Active" : "Inactive"}
          </Badge>
        </div>

        <div className="detail-grid">
          <div>
            <p className="detail-item__label">Roll Number</p>
            <p className="detail-item__value text-mono">{profile.roll_number || "-"}</p>
          </div>
          <div>
            <p className="detail-item__label">Email</p>
            <p className="detail-item__value">{profile.email || "-"}</p>
          </div>
          <div>
            <p className="detail-item__label">Department</p>
            <p className="detail-item__value">
              {profile.department ? `${profile.department.code} - ${profile.department.name}` : "-"}
            </p>
          </div>
          <div>
            <p className="detail-item__label">Semester</p>
            <p className="detail-item__value">
              {profile.semester ? `Semester ${profile.semester}` : "-"}
            </p>
          </div>
          <div>
            <p className="detail-item__label">Admission Year</p>
            <p className="detail-item__value">{profile.admission_year || "-"}</p>
          </div>
          <div>
            <p className="detail-item__label">Date of Birth</p>
            <p className="detail-item__value">{formatDate(profile.dob)}</p>
          </div>
          <div>
            <p className="detail-item__label">Gender</p>
            <p className="detail-item__value">{capitalize(profile.gender)}</p>
          </div>
          <div>
            <p className="detail-item__label">Phone</p>
            <p className="detail-item__value">{profile.phone || "-"}</p>
          </div>
          <div>
            <p className="detail-item__label">Address</p>
            <p className="detail-item__value">{profile.address || "-"}</p>
          </div>
        </div>
      </section>
    </div>
  );
}
