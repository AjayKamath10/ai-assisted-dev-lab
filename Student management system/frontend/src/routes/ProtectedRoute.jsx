import { Navigate, Outlet } from "react-router-dom";
import Spinner from "../components/ui/Spinner";
import { useAuth } from "../context/AuthContext";
import { ROLES } from "../utils/constants";

export default function ProtectedRoute({ allowedRoles }) {
  const { user, isLoading, isAuthenticated } = useAuth();

  if (isLoading) {
    return <Spinner fullPage label="Restoring session..." />;
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    const home = user.role === ROLES.ADMIN ? "/dashboard" : "/me";
    return <Navigate to={home} replace />;
  }

  return <Outlet />;
}
