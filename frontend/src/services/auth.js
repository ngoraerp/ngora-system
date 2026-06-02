import api from './api';

export const authAPI = {
  login: (credentials) => api.post('/auth/login/', credentials),
  logout: () => api.post('/auth/logout/', { refresh: localStorage.getItem('refresh_token') }),
  getMe: () => api.get('/auth/users/me/'),
  getPermissions: () => api.get('/auth/permissions/'),
  changePassword: (data) => api.post('/auth/password/change/', data),
  requestPasswordReset: (email) => api.post('/auth/password/reset-request/', { email }),
  confirmPasswordReset: (data) => api.post('/auth/password/reset-confirm/', data),
  getUsers: (params) => api.get('/auth/users/', { params }),
  getRoles: () => api.get('/auth/roles/'),
};
