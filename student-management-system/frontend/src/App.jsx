import { Route, Routes } from "react-router-dom";

import ProtectedRoute from "./routes/ProtectedRoute.jsx";
import RoleRedirect from "./routes/RoleRedirect.jsx";
import DashboardPage from "./pages/admin/DashboardPage.jsx";
import StudentsListPage from "./pages/admin/StudentsListPage.jsx";
import StudentDetailPage from "./pages/admin/StudentDetailPage.jsx";
import StudentFormPage from "./pages/admin/StudentFormPage.jsx";
import CoursesListPage from "./pages/admin/CoursesListPage.jsx";
import CourseDetailPage from "./pages/admin/CourseDetailPage.jsx";
import CourseFormPage from "./pages/admin/CourseFormPage.jsx";
import MyAttendancePage from "./pages/student/MyAttendancePage.jsx";
import MyMarksPage from "./pages/student/MyMarksPage.jsx";
import AttendancePage from "./pages/admin/AttendancePage.jsx";
import MarksPage from "./pages/admin/MarksPage.jsx";
import ChangePasswordPage from "./pages/ChangePasswordPage.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import MyProfilePage from "./pages/student/MyProfilePage.jsx";
import NotFoundPage from "./pages/NotFoundPage.jsx";

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<RoleRedirect />} />
      <Route path="/login" element={<LoginPage />} />
      <Route
        path="/settings/password"
        element={
          <ProtectedRoute>
            <ChangePasswordPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/dashboard"
        element={
          <ProtectedRoute allowedRoles={["admin"]}>
            <DashboardPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/students"
        element={
          <ProtectedRoute allowedRoles={["admin"]}>
            <StudentsListPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/students/new"
        element={
          <ProtectedRoute allowedRoles={["admin"]}>
            <StudentFormPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/students/:studentId/edit"
        element={
          <ProtectedRoute allowedRoles={["admin"]}>
            <StudentFormPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/students/:studentId"
        element={
          <ProtectedRoute allowedRoles={["admin"]}>
            <StudentDetailPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/courses"
        element={
          <ProtectedRoute allowedRoles={["admin"]}>
            <CoursesListPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/courses/new"
        element={
          <ProtectedRoute allowedRoles={["admin"]}>
            <CourseFormPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/courses/:courseId/edit"
        element={
          <ProtectedRoute allowedRoles={["admin"]}>
            <CourseFormPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/courses/:courseId"
        element={
          <ProtectedRoute allowedRoles={["admin"]}>
            <CourseDetailPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/attendance"
        element={
          <ProtectedRoute allowedRoles={["admin"]}>
            <AttendancePage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/marks"
        element={
          <ProtectedRoute allowedRoles={["admin"]}>
            <MarksPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/me"
        element={
          <ProtectedRoute allowedRoles={["student"]}>
            <MyProfilePage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/me/attendance"
        element={
          <ProtectedRoute allowedRoles={["student"]}>
            <MyAttendancePage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/me/marks"
        element={
          <ProtectedRoute allowedRoles={["student"]}>
            <MyMarksPage />
          </ProtectedRoute>
        }
      />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}
