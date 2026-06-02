import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { dashboardAPI } from '../../services/dashboard';
import { Card, Row, Col, Badge, ProgressBar } from 'react-bootstrap';

const HRDashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await dashboardAPI.getHRDashboard();
      setStats(response.data);
    } catch (error) {
      console.error('Failed to load HR dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="text-center py-5">
        <div className="loading-spinner mb-3" style={{ width: 40, height: 40 }}></div>
        <p className="text-muted">Loading HR dashboard...</p>
      </div>
    );
  }

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">HR Dashboard</h4>
          <p className="text-muted mb-0">Human Resources overview</p>
        </div>
        <div className="d-flex gap-2">
          <Link to="/employees/new" className="btn btn-primary">
            <i className="fas fa-user-plus me-2"></i>New Employee
          </Link>
        </div>
      </div>

      <Row className="g-3 mb-4">
        <Col md={3}>
          <div className="stat-card primary">
            <i className="fas fa-users stat-icon"></i>
            <div className="stat-value">{stats?.employees?.total || 0}</div>
            <div className="stat-label">Total Employees</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card success">
            <i className="fas fa-user-check stat-icon"></i>
            <div className="stat-value">{stats?.employees?.active || 0}</div>
            <div className="stat-label">Active</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card warning">
            <i className="fas fa-user-clock stat-icon"></i>
            <div className="stat-value">{stats?.employees?.on_probation || 0}</div>
            <div className="stat-label">On Probation</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card info">
            <i className="fas fa-user-plus stat-icon"></i>
            <div className="stat-value">{stats?.employees?.new_this_month || 0}</div>
            <div className="stat-label">New This Month</div>
          </div>
        </Col>
      </Row>

      <Row className="g-3 mb-4">
        <Col md={6}>
          <Card>
            <Card.Header className="d-flex justify-content-between">
              <span className="fw-bold"><i className="fas fa-user-check me-2 text-success"></i>Attendance Today</span>
              <Badge bg="success">{stats?.attendance?.present_today || 0} present</Badge>
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Present</span>
                <span className="fw-bold text-success">{stats?.attendance?.present_today || 0}</span>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Late</span>
                <span className="fw-bold text-warning">{stats?.attendance?.late_today || 0}</span>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">On Leave</span>
                <span className="fw-bold text-info">{stats?.attendance?.on_leave || 0}</span>
              </div>
              <div className="d-flex justify-content-between">
                <span className="text-muted">Absent</span>
                <span className="fw-bold text-danger">
                  {(stats?.employees?.active || 0) - (stats?.attendance?.present_today || 0)}
                </span>
              </div>
            </Card.Body>
          </Card>
        </Col>
        <Col md={6}>
          <Card>
            <Card.Header className="d-flex justify-content-between">
              <span className="fw-bold"><i className="fas fa-clipboard-check me-2 text-warning"></i>Pending Actions</span>
              <Badge bg="warning">{stats?.employees?.pending_approval || 0}</Badge>
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-3">
                <span className="text-muted">Employee Onboarding Pending</span>
                <Link to="/employees" className="btn btn-sm btn-outline-primary">
                  {stats?.employees?.pending_approval || 0} pending
                </Link>
              </div>
              <div className="d-flex justify-content-between mb-3">
                <span className="text-muted">Leave Requests</span>
                <Link to="/attendance/leave" className="btn btn-sm btn-outline-primary">
                  {stats?.leave?.pending_requests || 0} pending
                </Link>
              </div>
              <div className="d-flex justify-content-between">
                <span className="text-muted">Approved This Month</span>
                <span className="fw-bold text-success">{stats?.leave?.approved_this_month || 0}</span>
              </div>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <Row className="g-3">
        <Col md={12}>
          <Card>
            <Card.Header className="fw-bold">
              <i className="fas fa-file-alt me-2 text-info"></i>Document Management
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between align-items-center">
                <div>
                  <div className="h4 mb-1">{stats?.documents?.total || 0}</div>
                  <small className="text-muted">Total employee documents</small>
                </div>
                <div>
                  <div className="h4 mb-1">{stats?.documents?.uploaded_this_month || 0}</div>
                  <small className="text-muted">Uploaded this month</small>
                </div>
                <Link to="/employees" className="btn btn-outline-primary">
                  <i className="fas fa-folder-open me-2"></i>View Documents
                </Link>
              </div>
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default HRDashboard;
