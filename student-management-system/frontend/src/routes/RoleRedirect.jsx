import { Navigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext.jsx";

export default function RoleRedirect() {
  const { user, isLoading } = useAuth();

  if (isLoading) {
    return <p className="page-status" role="status">Restoring your session…</p>;
  }
  return <Navigate to={user?.role === "admin" ? "/dashboard" : user ? "/me" : "/login"} replace />;
}
