import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Card, Button, Badge } from 'react-bootstrap';
import { activitiesAPI } from '../../services/activities';
import DataTable from '../Common/DataTable';
import StatusBadge from '../Common/StatusBadge';
import { useAuth } from '../../context/AuthContext';
import { formatDate, getStatusBadge } from '../../utils/helpers';

const ActivityList = () => {
  const { hasRole } = useAuth();
  const [activities, setActivities] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchActivities();
  }, []);

  const fetchActivities = async () => {
    setLoading(true);
    try {
      const response = await activitiesAPI.getActivities();
      setActivities(response.data.results || response.data);
    } catch (error) {
      console.error('Failed to fetch activities:', error);
    } finally {
      setLoading(false);
    }
  };

  const columns = [
    { header: 'Activity #', accessor: 'activity_number', width: '120px' },
    { header: 'Title', accessor: 'title' },
    { header: 'Type', accessor: 'activity_type_display' },
    { header: 'Location', accessor: 'location' },
    { header: 'Dates', accessor: 'start_date', cell: (val, row) => `${formatDate(val)} - ${formatDate(row.end_date)}` },
    { header: 'Budget', accessor: 'total_budget', cell: (val) => `RWF ${Number(val).toLocaleString()}` },
    { header: 'Status', accessor: 'status', cell: (val) => <StatusBadge status={val} size="sm" /> },
    { header: 'Priority', accessor: 'priority', cell: (val) => <Badge bg={val === 'urgent' ? 'danger' : val === 'high' ? 'warning' : 'info'}>{val}</Badge> },
  ];

  const actions = (row) => (
    <>
      <Link to={`/activities/${row.id}/approve`} className="btn btn-sm btn-outline-primary me-1">
        <i className="fas fa-eye"></i>
      </Link>
      {row.is_editable && (
        <Button variant="outline-secondary" size="sm">
          <i className="fas fa-edit"></i>
        </Button>
      )}
    </>
  );

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">Activities</h4>
          <p className="text-muted mb-0">Activity planning and management</p>
        </div>
        <Link to="/activities/new" className="btn btn-primary">
          <i className="fas fa-plus me-2"></i>New Activity
        </Link>
      </div>

      <Card>
        <Card.Body>
          <DataTable
            data={activities}
            columns={columns}
            loading={loading}
            actions={actions}
            filters={[
              {
                key: 'status',
                label: 'Status',
                options: [
                  { value: 'draft', label: 'Draft' },
                  { value: 'submitted', label: 'Submitted' },
                  { value: 'approved', label: 'Approved' },
                  { value: 'execution', label: 'In Execution' },
                  { value: 'completed', label: 'Completed' },
                ]
              },
              {
                key: 'priority',
                label: 'Priority',
                options: [
                  { value: 'low', label: 'Low' },
                  { value: 'medium', label: 'Medium' },
                  { value: 'high', label: 'High' },
                  { value: 'urgent', label: 'Urgent' },
                ]
              }
            ]}
          />
        </Card.Body>
      </Card>
    </div>
  );
};

export default ActivityList;
