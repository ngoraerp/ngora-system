import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { NotificationProvider } from './context/NotificationContext';
import ProtectedRoute from './components/Auth/ProtectedRoute';
import Login from './components/Auth/Login';
import DashboardLayout from './components/Layout/DashboardLayout';
import EmployeeDashboard from './components/Dashboard/EmployeeDashboard';
import SupervisorDashboard from './components/Dashboard/SupervisorDashboard';
import DirectorDashboard from './components/Dashboard/DirectorDashboard';
import CEODashboard from './components/Dashboard/CEODashboard';
import HRDashboard from './components/Dashboard/HRDashboard';
import FinanceDashboard from './components/Dashboard/FinanceDashboard';
import EmployeeList from './components/HR/EmployeeList';
import EmployeeForm from './components/HR/EmployeeForm';
import EmployeeDetail from './components/HR/EmployeeDetail';
import CheckIn from './components/Attendance/CheckIn';
import AttendanceLog from './components/Attendance/AttendanceLog';
import OfficeMap from './components/Attendance/OfficeMap';
import ReportList from './components/Reports/ReportList';
import ReportForm from './components/Reports/ReportForm';
import ReportReview from './components/Reports/ReportReview';
import ActivityList from './components/Activities/ActivityList';
import ActivityForm from './components/Activities/ActivityForm';
import ActivityApproval from './components/Activities/ActivityApproval';
import PaymentList from './components/Finance/PaymentList';
import BudgetTracker from './components/Finance/BudgetTracker';
import VehicleList from './components/Vehicles/VehicleList';
import VehicleAssignment from './components/Vehicles/VehicleAssignment';

function App() {
  return (
    <AuthProvider>
      <NotificationProvider>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<ProtectedRoute><DashboardLayout /></ProtectedRoute>}>
            {/* Dashboard Routes */}
            <Route index element={<Navigate to="/dashboard" replace />} />
            <Route path="dashboard" element={<EmployeeDashboard />} />
            <Route path="supervisor-dashboard" element={<SupervisorDashboard />} />
            <Route path="director-dashboard" element={<DirectorDashboard />} />
            <Route path="ceo-dashboard" element={<CEODashboard />} />
            <Route path="hr-dashboard" element={<HRDashboard />} />
            <Route path="finance-dashboard" element={<FinanceDashboard />} />

            {/* HR Routes */}
            <Route path="employees" element={<EmployeeList />} />
            <Route path="employees/new" element={<EmployeeForm />} />
            <Route path="employees/:id" element={<EmployeeDetail />} />
            <Route path="employees/:id/edit" element={<EmployeeForm />} />

            {/* Attendance Routes */}
            <Route path="attendance/check-in" element={<CheckIn />} />
            <Route path="attendance/logs" element={<AttendanceLog />} />
            <Route path="attendance/offices" element={<OfficeMap />} />

            {/* Reports Routes */}
            <Route path="reports" element={<ReportList />} />
            <Route path="reports/new" element={<ReportForm />} />
            <Route path="reports/:id" element={<ReportReview />} />

            {/* Activities Routes */}
            <Route path="activities" element={<ActivityList />} />
            <Route path="activities/new" element={<ActivityForm />} />
            <Route path="activities/:id/approve" element={<ActivityApproval />} />

            {/* Finance Routes */}
            <Route path="payments" element={<PaymentList />} />
            <Route path="budget" element={<BudgetTracker />} />

            {/* Vehicles Routes */}
            <Route path="vehicles" element={<VehicleList />} />
            <Route path="vehicles/assign" element={<VehicleAssignment />} />
          </Route>
        </Routes>
      </NotificationProvider>
    </AuthProvider>
  );
}

export default App;
