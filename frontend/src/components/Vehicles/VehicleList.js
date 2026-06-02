import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Card, Button, Badge } from 'react-bootstrap';
import { vehiclesAPI } from '../../services/vehicles';
import DataTable from '../Common/DataTable';
import { useAuth } from '../../context/AuthContext';
import { formatDate, getStatusBadge } from '../../utils/helpers';

const VehicleList = () => {
  const { hasRole } = useAuth();
  const [vehicles, setVehicles] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchVehicles();
  }, []);

  const fetchVehicles = async () => {
    setLoading(true);
    try {
      const response = await vehiclesAPI.getVehicles();
      setVehicles(response.data.results || response.data);
    } catch (error) {
      console.error('Failed to fetch vehicles:', error);
    } finally {
      setLoading(false);
    }
  };

  const columns = [
    { header: 'Registration', accessor: 'registration_number', width: '120px' },
    { header: 'Make/Model', accessor: 'make', cell: (val, row) => `${val} ${row.model} (${row.year})` },
    { header: 'Type', accessor: 'vehicle_type_display' },
    { header: 'Category', accessor: 'category', cell: (val) => <Badge bg="info">{val}</Badge> },
    { header: 'Status', accessor: 'status', cell: (val) => <Badge bg={getStatusBadge(val)}>{val}</Badge> },
    { header: 'Mileage', accessor: 'current_mileage', cell: (val) => `${Number(val).toLocaleString()} km` },
    { header: 'Driver', accessor: 'assigned_driver_name', cell: (val) => val || 'Unassigned' },
    { header: 'Next Service', accessor: 'next_service_due', type: 'date' },
  ];

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">Vehicle Fleet</h4>
          <p className="text-muted mb-0">Manage vehicles and assignments</p>
        </div>
        {(hasRole('admin') || hasRole('finance_manager')) && (
          <Button variant="primary">
            <i className="fas fa-plus me-2"></i>New Vehicle
          </Button>
        )}
      </div>

      <Card>
        <Card.Body>
          <DataTable
            data={vehicles}
            columns={columns}
            loading={loading}
            filters={[
              {
                key: 'status',
                label: 'Status',
                options: [
                  { value: 'available', label: 'Available' },
                  { value: 'in_use', label: 'In Use' },
                  { value: 'maintenance', label: 'Maintenance' },
                  { value: 'reserved', label: 'Reserved' },
                ]
              },
              {
                key: 'category',
                label: 'Category',
                options: [
                  { value: 'pool', label: 'Pool' },
                  { value: 'executive', label: 'Executive' },
                  { value: 'field', label: 'Field' },
                  { value: 'emergency', label: 'Emergency' },
                ]
              }
            ]}
          />
        </Card.Body>
      </Card>
    </div>
  );
};

export default VehicleList;
