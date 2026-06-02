import api from './api';

export const hrAPI = {
  // Employees
  getEmployees: (params) => api.get('/hr/employees/', { params }),
  getEmployee: (id) => api.get(`/hr/employees/${id}/`),
  createEmployee: (data) => api.post('/hr/employees/', data),
  updateEmployee: (id, data) => api.patch(`/hr/employees/${id}/`, data),
  deleteEmployee: (id) => api.delete(`/hr/employees/${id}/`),
  approveEmployee: (id, data) => api.post(`/hr/employees/${id}/approve/`, data),
  terminateEmployee: (id) => api.post(`/hr/employees/${id}/terminate/`),
  uploadDocument: (id, formData) => api.post(`/hr/employees/${id}/upload_document/`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  getPendingApprovals: () => api.get('/hr/employees/pending_approvals/'),
  getStatistics: () => api.get('/hr/employees/statistics/'),

  // Departments
  getDepartments: (params) => api.get('/hr/departments/', { params }),
  getDepartment: (id) => api.get(`/hr/departments/${id}/`),
  createDepartment: (data) => api.post('/hr/departments/', data),
  updateDepartment: (id, data) => api.patch(`/hr/departments/${id}/`, data),

  // Documents
  getDocuments: (params) => api.get('/hr/documents/', { params }),

  // Audit Log
  getAuditLog: (params) => api.get('/hr/audit-log/', { params }),

  // Promotions
  getPromotions: (params) => api.get('/hr/promotions/', { params }),
  createPromotion: (data) => api.post('/hr/promotions/', data),
  approvePromotion: (id) => api.post(`/hr/promotions/${id}/approve/`),
};
