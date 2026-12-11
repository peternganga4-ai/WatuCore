import { Routes, Route } from 'react-router-dom';

import PublicLayout from '../layouts/PublicLayout';
import AuthLayout from '../layouts/AuthLayout';
import AppLayout from '../layouts/AppLayout';
import { HomeRedirect, RequireAuth, RequireRole } from './guards';

import Landing from '../pages/public/Landing';
import Login from '../pages/public/Login';
import Register from '../pages/public/Register';
import VerifyEmail from '../pages/public/VerifyEmail';
import ActivateInvitation from '../pages/public/ActivateInvitation';
import NotFound from '../pages/public/NotFound';

import HRDashboard from '../pages/dashboard/HRDashboard';
import EmployeeDashboard from '../pages/dashboard/EmployeeDashboard';
import EmployeeList from '../pages/employees/EmployeeList';
import AddEmployee from '../pages/employees/AddEmployee';
import EmployeeProfile from '../pages/employees/EmployeeProfile';

import AttendancePage from '../pages/attendance/AttendancePage';
import LeavePage from '../pages/leave/LeavePage';
import PayrollPage from '../pages/payroll/PayrollPage';
import MyPayslipsPage from '../pages/payroll/MyPayslipsPage';
import ReportsPage from '../pages/reports/ReportsPage';
import RecruitmentPage from '../pages/recruitment/RecruitmentPage';
import PerformancePage from '../pages/performance/PerformancePage';
import SettingsPage from '../pages/settings/SettingsPage';
import NotificationsPage from '../pages/notifications/NotificationsPage';
import AnnouncementsPage from '../pages/announcements/AnnouncementsPage';
import HelpPage from '../pages/help/HelpPage';
import PlatformPage from '../pages/platform/PlatformPage';
import UsersPage from '../pages/admin/UsersPage';
import ProfilePage from '../pages/profile/ProfilePage';
import ChangePasswordPage from '../pages/profile/ChangePasswordPage';
import MyDocumentsPage from '../pages/documents/MyDocumentsPage';
import EmployeeRequestsPage from '../pages/requests/EmployeeRequestsPage';
import AuditLogPage from '../pages/audit/AuditLogPage';
import { useAuth } from '../context/AuthContext';

/** Dashboard picks the right variant from the authenticated session state. */
function DashboardRoute() {
  const { role } = useAuth();
  return role === 'employee' ? <EmployeeDashboard /> : <HRDashboard />;
}

export default function AppRoutes() {
  return (
    <Routes>
      {/* Public marketing site */}
      <Route element={<PublicLayout />}>
        <Route path="/" element={<Landing />} />
      </Route>

      {/* Auth screens */}
      <Route element={<AuthLayout />}>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/verify-email" element={<VerifyEmail />} />
        <Route path="/activate-invitation" element={<ActivateInvitation />} />
      </Route>

      {/* Signed-in workspace */}
      <Route element={<RequireAuth />}>
        {/* Outside AppLayout: usable while other API calls are refused (forced change). */}
        <Route path="/app/change-password" element={<ChangePasswordPage />} />
        <Route path="/app" element={<AppLayout />}>
          <Route element={<RequireRole />}>
            <Route index element={<HomeRedirect />} />
            <Route path="dashboard" element={<DashboardRoute />} />

            <Route path="employees" element={<EmployeeList />} />
            <Route path="employees/new" element={<AddEmployee />} />
            <Route path="employees/:id" element={<EmployeeProfile />} />

            <Route path="attendance" element={<AttendancePage />} />
            <Route path="leave" element={<LeavePage />} />
            <Route path="payroll" element={<PayrollPage />} />
            <Route path="payslips" element={<MyPayslipsPage />} />
            <Route path="recruitment" element={<RecruitmentPage />} />
            <Route path="performance" element={<PerformancePage />} />
            <Route path="reports" element={<ReportsPage />} />
            <Route path="settings" element={<SettingsPage />} />
            <Route path="profile" element={<ProfilePage />} />
            <Route path="notifications" element={<NotificationsPage />} />
            <Route path="announcements" element={<AnnouncementsPage />} />
            <Route path="help" element={<HelpPage />} />
            <Route path="platform" element={<PlatformPage />} />
            <Route path="users" element={<UsersPage />} />
            <Route path="documents" element={<MyDocumentsPage />} />
            <Route path="requests" element={<EmployeeRequestsPage />} />
            <Route path="audit" element={<AuditLogPage />} />
          </Route>
        </Route>
      </Route>

      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}
