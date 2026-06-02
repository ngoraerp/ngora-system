import api from './api';

export const activitiesAPI = {
  getActivities: (params) => api.get('/activities/activities/', { params }),
  getActivity: (id) => api.get(`/activities/activities/${id}/`),
  createActivity: (data) => api.post('/activities/activities/', data),
  updateActivity: (id, data) => api.patch(`/activities/activities/${id}/`, data),
  deleteActivity: (id) => api.delete(`/activities/activities/${id}/`),
  submitActivity: (id) => api.post(`/activities/activities/${id}/submit/`),
  approveActivity: (id, data) => api.post(`/activities/activities/${id}/approve/`, data),
  startExecution: (id) => api.post(`/activities/activities/${id}/start_execution/`),
  addProgress: (id, data) => api.post(`/activities/activities/${id}/add_progress/`, data),
  completeActivity: (id) => api.post(`/activities/activities/${id}/complete/`),
  submitReport: (id, data) => api.post(`/activities/activities/${id}/submit_report/`, data),
  getPendingApprovals: () => api.get('/activities/activities/pending_approvals/'),
  getStatistics: () => api.get('/activities/activities/statistics/'),

  // Staff
  getStaff: (params) => api.get('/activities/staff/', { params }),
  addStaff: (data) => api.post('/activities/staff/', data),

  // Budget
  getBudgetItems: (params) => api.get('/activities/budget/', { params }),
  addBudgetItem: (data) => api.post('/activities/budget/', data),
};
