import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Form, Button, Badge } from 'react-bootstrap';
import { attendanceAPI } from '../../services/attendance';
import DataTable from '../Common/DataTable';
import { formatDate, formatDateTime, getStatusBadge } from '../../utils/helpers';

const AttendanceLog = () => {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    start_date: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
    end_date: new Date().toISOString().split('T')[0],
    status: '',
    check_type: '',
  });

  useEffect(() => {
    fetchLogs();
  }, []);

  const fetchLogs = async () => {
    setLoading(true);
    try {
      const response = await attendanceAPI.getAttendanceLogs(filters);
      setLogs(response.data.results || response.data);
    } catch (error) {
      console.error('Failed to fetch logs:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }));
  };

  const columns = [
    { header: 'Employee', accessor: 'employee_name' },
    { header: 'Type', accessor: 'check_type_display' },
    { header: 'Date', accessor: 'date', type: 'date' },
    { header: 'Time', accessor: 'timestamp', type: 'datetime' },
    { header: 'Status', accessor: 'status', type: 'status' },
    { header: 'Office', accessor: 'office_name' },
    { header: 'Distance', accessor: 'distance_from_office', cell: (val) => val ? `${val}m` : '-' },
    { header: 'Valid', accessor: 'is_valid', type: 'boolean' },
  ];

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">Attendance Logs</h4>
          <p className="text-muted mb-0">View and filter attendance records</p>
        </div>
      </div>

      <Card className="mb-4">
        <Card.Body>
          <Row className="g-2 align-items-end">
            <Col md={3}>
              <Form.Label>Start Date</Form.Label>
              <Form.Control
                type="date"
                value={filters.start_date}
                onChange={(e) => handleFilterChange('start_date', e.target.value)}
              />
            </Col>
            <Col md={3}>
              <Form.Label>End Date</Form.Label>
              <Form.Control
                type="date"
                value={filters.end_date}
                onChange={(e) => handleFilterChange('end_date', e.target.value)}
              />
            </Col>
            <Col md={2}>
              <Form.Label>Status</Form.Label>
              <Form.Select
                value={filters.status}
                onChange={(e) => handleFilterChange('status', e.target.value)}
              >
                <option value="">All</option>
                <option value="in_office">In Office</option>
                <option value="out_of_office">Out of Office</option>
                <option value="remote">Remote</option>
                <option value="absent">Absent</option>
              </Form.Select>
            </Col>
            <Col md={2}>
              <Form.Label>Type</Form.Label>
              <Form.Select
                value={filters.check_type}
                onChange={(e) => handleFilterChange('check_type', e.target.value)}
              >
                <option value="">All</option>
                <option value="check_in">Check In</option>
                <option value="check_out">Check Out</option>
              </Form.Select>
            </Col>
            <Col md={2}>
              <Button variant="primary" onClick={fetchLogs} className="w-100">
                <i className="fas fa-search me-2"></i>Filter
              </Button>
            </Col>
          </Row>
        </Card.Body>
      </Card>

      <DataTable
        data={logs}
        columns={columns}
        loading={loading}
        pagination={true}
        pageSize={20}
      />
    </div>
  );
};

export default AttendanceLog;
