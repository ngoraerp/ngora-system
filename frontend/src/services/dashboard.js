import api from './api';

export const dashboardAPI = {
  getEmployeeDashboard: () => api.get('/dashboard/employee/'),
  getSupervisorDashboard: () => api.get('/dashboard/supervisor/'),
  getDirectorDashboard: () => api.get('/dashboard/director/'),
  getCEODashboard: () => api.get('/dashboard/ceo/'),
  getHRDashboard: () => api.get('/dashboard/hr/'),
  getFinanceDashboard: () => api.get('/dashboard/finance/'),
  getSystemHealth: () => api.get('/dashboard/health/'),
};
