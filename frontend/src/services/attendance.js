import api from './api';

export const attendanceAPI = {
  // Offices
  getOffices: (params) => api.get('/attendance/offices/', { params }),
  getOffice: (id) => api.get(`/attendance/offices/${id}/`),
  createOffice: (data) => api.post('/attendance/offices/', data),
  updateOffice: (id, data) => api.patch(`/attendance/offices/${id}/`, data),
  deleteOffice: (id) => api.delete(`/attendance/offices/${id}/`),
  getNearbyOffices: (lat, lon, radius) => api.get('/attendance/offices/nearby/', { params: { lat, lon, radius } }),
  getOfficeEmployees: (id) => api.get(`/attendance/offices/${id}/employees/`),
  getOfficeStatistics: () => api.get('/attendance/offices/statistics/'),

  // Attendance
  checkIn: (data) => api.post('/attendance/logs/check_in/', data),
  checkOut: (data) => api.post('/attendance/logs/check_out/', data),
  getAttendanceLogs: (params) => api.get('/attendance/logs/', { params }),
  getMyAttendance: (params) => api.get('/attendance/logs/my_attendance/', { params }),
  getTeamAttendance: (params) => api.get('/attendance/logs/team_attendance/', { params }),

  // Summaries
  getSummaries: (params) => api.get('/attendance/summaries/', { params }),
  getMonthlyReport: (year, month) => api.get('/attendance/summaries/monthly_report/', { params: { year, month } }),

  // Leave
  getLeaveRequests: (params) => api.get('/attendance/leave/', { params }),
  getLeave: (id) => api.get(`/attendance/leave/${id}/`),
  createLeave: (data) => api.post('/attendance/leave/', data),
  updateLeave: (id, data) => api.patch(`/attendance/leave/${id}/`, data),
  supervisorApprove: (id, data) => api.post(`/attendance/leave/${id}/supervisor_approve/`, data),
  hrApprove: (id, data) => api.post(`/attendance/leave/${id}/hr_approve/`, data),

  // Assignments
  getAssignments: (params) => api.get('/attendance/assignments/', { params }),
  createAssignment: (data) => api.post('/attendance/assignments/', data),
};
