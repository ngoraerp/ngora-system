import api from './api';

export const vehiclesAPI = {
  // Vehicles
  getVehicles: (params) => api.get('/vehicles/vehicles/', { params }),
  getVehicle: (id) => api.get(`/vehicles/vehicles/${id}/`),
  createVehicle: (data) => api.post('/vehicles/vehicles/', data),
  updateVehicle: (id, data) => api.patch(`/vehicles/vehicles/${id}/`, data),
  deleteVehicle: (id) => api.delete(`/vehicles/vehicles/${id}/`),
  getAvailableVehicles: () => api.get('/vehicles/vehicles/available/'),
  getNeedingMaintenance: () => api.get('/vehicles/vehicles/needing_maintenance/'),
  autoAssign: (data) => api.post('/vehicles/vehicles/auto_assign/', data),
  getVehicleStatistics: () => api.get('/vehicles/vehicles/statistics/'),

  // Drivers
  getDrivers: (params) => api.get('/vehicles/drivers/', { params }),
  getDriver: (id) => api.get(`/vehicles/drivers/${id}/`),
  createDriver: (data) => api.post('/vehicles/drivers/', data),
  updateDriver: (id, data) => api.patch(`/vehicles/drivers/${id}/`, data),
  deleteDriver: (id) => api.delete(`/vehicles/drivers/${id}/`),
  getAvailableDrivers: () => api.get('/vehicles/drivers/available/'),
  assignVehicle: (id, data) => api.post(`/vehicles/drivers/${id}/assign_vehicle/`, data),
  unassignVehicle: (id) => api.post(`/vehicles/drivers/${id}/unassign_vehicle/`),
  getDriverStatistics: () => api.get('/vehicles/drivers/statistics/'),

  // Assignments
  getAssignments: (params) => api.get('/vehicles/assignments/', { params }),
  getAssignment: (id) => api.get(`/vehicles/assignments/${id}/`),
  createAssignment: (data) => api.post('/vehicles/assignments/', data),
  startTrip: (id, data) => api.post(`/vehicles/assignments/${id}/start_trip/`, data),
  endTrip: (id, data) => api.post(`/vehicles/assignments/${id}/end_trip/`, data),

  // Trip Logs
  getTripLogs: (params) => api.get('/vehicles/trip-logs/', { params }),

  // Maintenance
  getMaintenanceRecords: (params) => api.get('/vehicles/maintenance/', { params }),
  getMaintenanceRecord: (id) => api.get(`/vehicles/maintenance/${id}/`),
  createMaintenanceRecord: (data) => api.post('/vehicles/maintenance/', data),
  updateMaintenanceRecord: (id, data) => api.patch(`/vehicles/maintenance/${id}/`, data),
  getUpcomingMaintenance: () => api.get('/vehicles/maintenance/upcoming/'),
  getMaintenanceStatistics: () => api.get('/vehicles/maintenance/statistics/'),
};
