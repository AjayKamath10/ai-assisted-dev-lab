import { NavLink } from "react-router-dom";
import { ROLES } from "../../utils/constants";
import "./Sidebar.css";

const ADMIN_LINKS = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/students", label: "Students" },
  { to: "/courses", label: "Courses" },
  { to: "/attendance", label: "Attendance" },
  { to: "/marks", label: "Marks" },
  { to: "/change-password", label: "Change Password" },
];

const STUDENT_LINKS = [
  { to: "/me", label: "My Profile", end: true },
  { to: "/me/courses", label: "My Courses" },
  { to: "/me/attendance", label: "My Attendance" },
  { to: "/me/marks", label: "My Marks" },
  { to: "/change-password", label: "Change Password" },
];

export default function Sidebar({ role, isOpen, onClose }) {
  const links = role === ROLES.ADMIN ? ADMIN_LINKS : STUDENT_LINKS;

  return (
    <>
      {isOpen && (
        <div className="sidebar-backdrop" onClick={onClose} aria-hidden="true" />
      )}
      <aside className={`sidebar ${isOpen ? "sidebar--open" : ""}`} aria-label="Main navigation">
        <div className="sidebar__brand">
          <span className="sidebar__logo">SMS Portal</span>
          <button
            type="button"
            className="sidebar__close"
            onClick={onClose}
            aria-label="Close navigation menu"
          >
            &times;
          </button>
        </div>
        <nav className="sidebar__nav">
          {links.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={Boolean(item.end)}
              onClick={onClose}
              className={({ isActive }) =>
                `sidebar__link ${isActive ? "sidebar__link--active" : ""}`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </aside>
    </>
  );
}
