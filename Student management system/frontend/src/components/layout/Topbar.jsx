import { useNavigate } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";
import Badge from "../ui/Badge";
import Button from "../ui/Button";
import "./Topbar.css";

export default function Topbar({ onMenuToggle }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login", { replace: true });
  };

  return (
    <header className="topbar">
      <div className="topbar__left">
        <button
          type="button"
          className="topbar__menu-btn"
          onClick={onMenuToggle}
          aria-label="Open navigation menu"
        >
          Menu
        </button>
      </div>
      <div className="topbar__right">
        {user && (
          <div className="topbar__user">
            <span className="topbar__name">{user.name || user.email}</span>
            <Badge variant={user.role === "admin" ? "primary" : "neutral"}>
              {user.role === "admin" ? "Admin" : "Student"}
            </Badge>
          </div>
        )}
        <Button variant="secondary" size="sm" onClick={handleLogout}>
          Logout
        </Button>
      </div>
    </header>
  );
}
