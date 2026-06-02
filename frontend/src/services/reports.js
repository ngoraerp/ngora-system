import api from './api';

export const reportsAPI = {
  getReports: (params) => api.get('/reports/reports/', { params }),
  getReport: (id) => api.get(`/reports/reports/${id}/`),
  createReport: (data) => api.post('/reports/reports/', data),
  updateReport: (id, data) => api.patch(`/reports/reports/${id}/`, data),
  deleteReport: (id) => api.delete(`/reports/reports/${id}/`),
  submitReport: (id) => api.post(`/reports/reports/${id}/submit/`),
  reviewReport: (id, data) => api.post(`/reports/reports/${id}/review/`, data),
  archiveReport: (id) => api.post(`/reports/reports/${id}/archive/`),
  getPendingReviews: () => api.get('/reports/reports/pending_reviews/'),
  getMyReports: () => api.get('/reports/reports/my_reports/'),
  getStatistics: () => api.get('/reports/reports/statistics/'),

  // Reviews
  getReviews: (params) => api.get('/reports/reviews/', { params }),

  // Files
  getFiles: (params) => api.get('/reports/files/', { params }),
  uploadFile: (data) => api.post('/reports/files/', data, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
};
