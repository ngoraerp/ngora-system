import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Card, Button, Badge } from 'react-bootstrap';
import { hrAPI } from '../../services/hr';
import DataTable from '../Common/DataTable';
import StatusBadge from '../Common/StatusBadge';
import { useAuth } from '../../context/AuthContext';
import { formatDate, getStatusBadge } from '../../utils/helpers';

const EmployeeList = () => {
  const { hasRole } = useAuth();
  const [employees, setEmployees] = useState([]);
  const [loading, setLoading] = useState(true);
  const [statistics, setStatistics] = useState(null);

  useEffect(() => {
    fetchEmployees();
    if (hasRole('hr_manager') || hasRole('admin')) {
      fetchStatistics();
    }
  }, []);

  const fetchEmployees = async () => {
    setLoading(true);
    try {
      const response = await hrAPI.getEmployees();
      setEmployees(response.data.results || response.data);
    } catch (error) {
      console.error('Failed to fetch employees:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchStatistics = async () => {
    try {
      const response = await hrAPI.getStatistics();
      setStatistics(response.data);
    } catch (error) {
      console.error('Failed to fetch statistics:', error);
    }
  };

  const columns = [
    { header: 'Employee #', accessor: 'employee_number', width: '120px' },
    { header: 'Name', accessor: 'full_name' },
    { header: 'Department', accessor: 'department_name' },
    { header: 'Job Title', accessor: 'job_title' },
    { header: 'Status', accessor: 'status_display', cell: (val) => <Badge bg={getStatusBadge(val)}>{val}</Badge> },
    { header: 'Approval', accessor: 'approval_display', cell: (val) => <StatusBadge status={val} size="sm" /> },
    { header: 'Office', accessor: 'primary_office_name' },
    { header: 'Joined', accessor: 'date_joined', type: 'date' },
  ];

  const actions = (row) => (
    <>
      <Link to={`/employees/${row.id}`} className="btn btn-sm btn-outline-primary me-1">
        <i className="fas fa-eye"></i>
      </Link>
      {(hasRole('hr_officer') || hasRole('hr_manager') || hasRole('admin')) && (
        <Link to={`/employees/${row.id}/edit`} className="btn btn-sm btn-outline-secondary">
          <i className="fas fa-edit"></i>
        </Link>
      )}
    </>
  );

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">Employee Management</h4>
          <p className="text-muted mb-0">Manage employee records and approvals</p>
        </div>
        {(hasRole('hr_officer') || hasRole('hr_manager') || hasRole('admin')) && (
          <Link to="/employees/new" className="btn btn-primary">
            <i className="fas fa-user-plus me-2"></i>New Employee
          </Link>
        )}
      </div>

      {statistics && (
        <div className="row g-3 mb-4">
          <div className="col-md-3">
            <div className="stat-card primary">
              <i className="fas fa-users stat-icon"></i>
              <div className="stat-value">{statistics.total_employees || 0}</div>
              <div className="stat-label">Total Employees</div>
            </div>
          </div>
          <div className="col-md-3">
            <div className="stat-card success">
              <i className="fas fa-user-check stat-icon"></i>
              <div className="stat-value">{statistics.active_employees || 0}</div>
              <div className="stat-label">Active</div>
            </div>
          </div>
          <div className="col-md-3">
            <div className="stat-card warning">
              <i className="fas fa-clock stat-icon"></i>
              <div className="stat-value">{statistics.pending_approvals || 0}</div>
              <div className="stat-label">Pending Approvals</div>
            </div>
          </div>
          <div className="col-md-3">
            <div className="stat-card info">
              <i className="fas fa-building stat-icon"></i>
              <div className="stat-value">{statistics.by_department?.length || 0}</div>
              <div className="stat-label">Departments</div>
            </div>
          </div>
        </div>
      )}

      <Card>
        <Card.Body>
          <DataTable
            data={employees}
            columns={columns}
            loading={loading}
            actions={actions}
            onRowClick={(row) => window.location.href = `/employees/${row.id}`}
            filters={[
              {
                key: 'employment_status',
                label: 'Status',
                options: [
                  { value: 'active', label: 'Active' },
                  { value: 'probation', label: 'Probation' },
                  { value: 'suspended', label: 'Suspended' },
                ]
              },
              {
                key: 'approval_status',
                label: 'Approval',
                options: [
                  { value: 'draft', label: 'Draft' },
                  { value: 'pending_hr', label: 'Pending HR' },
                  { value: 'approved', label: 'Approved' },
                  { value: 'rejected', label: 'Rejected' },
                ]
              }
            ]}
          />
        </Card.Body>
      </Card>
    </div>
  );
};

export default EmployeeList;
