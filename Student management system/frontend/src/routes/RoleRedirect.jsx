import { Navigate } from "react-router-dom";
import Spinner from "../components/ui/Spinner";
import { useAuth } from "../context/AuthContext";
import { ROLES } from "../utils/constants";

export default function RoleRedirect() {
  const { user, isLoading, isAuthenticated } = useAuth();

  if (isLoading) {
    return <Spinner fullPage label="Loading..." />;
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  const destination = user.role === ROLES.ADMIN ? "/dashboard" : "/me";
  return <Navigate to={destination} replace />;
}
