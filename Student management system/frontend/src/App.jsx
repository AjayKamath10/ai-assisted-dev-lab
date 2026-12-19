import { Route, Routes } from "react-router-dom";
import AppLayout from "./components/layout/AppLayout";
import ChangePasswordPage from "./pages/ChangePasswordPage";
import LoginPage from "./pages/LoginPage";
import NotFoundPage from "./pages/NotFoundPage";
import AttendancePage from "./pages/admin/AttendancePage";
import CourseDetailPage from "./pages/admin/CourseDetailPage";
import CourseFormPage from "./pages/admin/CourseFormPage";
import CoursesListPage from "./pages/admin/CoursesListPage";
import DashboardPage from "./pages/admin/DashboardPage";
import MarksPage from "./pages/admin/MarksPage";
import StudentDetailPage from "./pages/admin/StudentDetailPage";
import StudentFormPage from "./pages/admin/StudentFormPage";
import StudentsListPage from "./pages/admin/StudentsListPage";
import MyAttendancePage from "./pages/student/MyAttendancePage";
import MyCoursesPage from "./pages/student/MyCoursesPage";
import MyMarksPage from "./pages/student/MyMarksPage";
import MyProfilePage from "./pages/student/MyProfilePage";
import ProtectedRoute from "./routes/ProtectedRoute";
import RoleRedirect from "./routes/RoleRedirect";
import { ROLES } from "./utils/constants";

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/" element={<RoleRedirect />} />

      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route path="/change-password" element={<ChangePasswordPage />} />
        </Route>
      </Route>

      <Route element={<ProtectedRoute allowedRoles={[ROLES.ADMIN]} />}>
        <Route element={<AppLayout />}>
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/students" element={<StudentsListPage />} />
          <Route path="/students/new" element={<StudentFormPage />} />
          <Route path="/students/:id" element={<StudentDetailPage />} />
          <Route path="/students/:id/edit" element={<StudentFormPage />} />
          <Route path="/courses" element={<CoursesListPage />} />
          <Route path="/courses/new" element={<CourseFormPage />} />
          <Route path="/courses/:id" element={<CourseDetailPage />} />
          <Route path="/courses/:id/edit" element={<CourseFormPage />} />
          <Route path="/attendance" element={<AttendancePage />} />
          <Route path="/marks" element={<MarksPage />} />
        </Route>
      </Route>

      <Route element={<ProtectedRoute allowedRoles={[ROLES.STUDENT]} />}>
        <Route element={<AppLayout />}>
          <Route path="/me" element={<MyProfilePage />} />
          <Route path="/me/courses" element={<MyCoursesPage />} />
          <Route path="/me/attendance" element={<MyAttendancePage />} />
          <Route path="/me/marks" element={<MyMarksPage />} />
        </Route>
      </Route>

      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}
