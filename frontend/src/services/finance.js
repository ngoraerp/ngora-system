import api from './api';

export const financeAPI = {
  // Budget Periods
  getBudgetPeriods: (params) => api.get('/finance/budget-periods/', { params }),
  getBudgetPeriod: (id) => api.get(`/finance/budget-periods/${id}/`),
  createBudgetPeriod: (data) => api.post('/finance/budget-periods/', data),
  updateBudgetPeriod: (id, data) => api.patch(`/finance/budget-periods/${id}/`, data),

  // Department Budgets
  getDepartmentBudgets: (params) => api.get('/finance/department-budgets/', { params }),
  getBudgetUtilization: () => api.get('/finance/department-budgets/utilization/'),

  // Payments
  getPayments: (params) => api.get('/finance/payments/', { params }),
  getPayment: (id) => api.get(`/finance/payments/${id}/`),
  createPayment: (data) => api.post('/finance/payments/', data),
  submitPayment: (id) => api.post(`/finance/payments/${id}/submit/`),
  approvePayment: (id, data) => api.post(`/finance/payments/${id}/approve/`, data),
  processPayment: (id, data) => api.post(`/finance/payments/${id}/process/`, data),
  uploadProof: (id, formData) => api.post(`/finance/payments/${id}/upload_proof/`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  verifyPayment: (id) => api.post(`/finance/payments/${id}/verify/`),
  getPendingApprovals: () => api.get('/finance/payments/pending_approvals/'),
  getPaymentStatistics: () => api.get('/finance/payments/statistics/'),

  // Payment Documents
  getPaymentDocuments: (params) => api.get('/finance/payment-documents/', { params }),

  // Expense Claims
  getExpenseClaims: (params) => api.get('/finance/expense-claims/', { params }),
  getExpenseClaim: (id) => api.get(`/finance/expense-claims/${id}/`),
  createExpenseClaim: (data) => api.post('/finance/expense-claims/', data),
  approveExpenseClaim: (id, data) => api.post(`/finance/expense-claims/${id}/approve/`, data),
};
