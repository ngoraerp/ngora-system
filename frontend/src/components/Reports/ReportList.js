import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Card, Button, Badge } from 'react-bootstrap';
import { reportsAPI } from '../../services/reports';
import DataTable from '../Common/DataTable';
import StatusBadge from '../Common/StatusBadge';
import { useAuth } from '../../context/AuthContext';
import { formatDate, getStatusBadge } from '../../utils/helpers';

const ReportList = () => {
  const { hasRole } = useAuth();
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchReports();
  }, []);

  const fetchReports = async () => {
    setLoading(true);
    try {
      const response = await reportsAPI.getReports();
      setReports(response.data.results || response.data);
    } catch (error) {
      console.error('Failed to fetch reports:', error);
    } finally {
      setLoading(false);
    }
  };

  const columns = [
    { header: 'Title', accessor: 'title' },
    { header: 'Type', accessor: 'report_type_display' },
    { header: 'Employee', accessor: 'employee_name' },
    { header: 'Period', accessor: 'period_start', cell: (val, row) => `${formatDate(val)} - ${formatDate(row.period_end)}` },
    { header: 'Status', accessor: 'status', cell: (val) => <StatusBadge status={val} size="sm" /> },
    { header: 'Submitted', accessor: 'submitted_at', type: 'datetime' },
    { header: 'Rating', accessor: 'supervisor_rating', cell: (val) => val ? `${val}/5` : '-' },
  ];

  const actions = (row) => (
    <>
      <Link to={`/reports/${row.id}`} className="btn btn-sm btn-outline-primary me-1">
        <i className="fas fa-eye"></i>
      </Link>
      {row.is_editable && (
        <Link to={`/reports/${row.id}/edit`} className="btn btn-sm btn-outline-secondary">
          <i className="fas fa-edit"></i>
        </Link>
      )}
    </>
  );

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">Reports</h4>
          <p className="text-muted mb-0">Employee reports and submissions</p>
        </div>
        <Link to="/reports/new" className="btn btn-primary">
          <i className="fas fa-plus me-2"></i>New Report
        </Link>
      </div>

      <Card>
        <Card.Body>
          <DataTable
            data={reports}
            columns={columns}
            loading={loading}
            actions={actions}
            filters={[
              {
                key: 'report_type',
                label: 'Type',
                options: [
                  { value: 'weekly', label: 'Weekly' },
                  { value: 'monthly', label: 'Monthly' },
                  { value: 'daily', label: 'Daily' },
                ]
              },
              {
                key: 'status',
                label: 'Status',
                options: [
                  { value: 'draft', label: 'Draft' },
                  { value: 'submitted', label: 'Submitted' },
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

export default ReportList;
