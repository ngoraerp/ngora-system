import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { dashboardAPI } from '../../services/dashboard';
import DataTable from '../Common/DataTable';
import { Card, Row, Col, Badge, ProgressBar } from 'react-bootstrap';

const SupervisorDashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await dashboardAPI.getSupervisorDashboard();
      setStats(response.data);
    } catch (error) {
      console.error('Failed to load dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="text-center py-5">
        <div className="loading-spinner mb-3" style={{ width: 40, height: 40 }}></div>
        <p className="text-muted">Loading supervisor dashboard...</p>
      </div>
    );
  }

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">Supervisor Dashboard</h4>
          <p className="text-muted mb-0">Team overview and pending approvals</p>
        </div>
        <div className="d-flex gap-2">
          <Link to="/employees" className="btn btn-outline-primary">
            <i className="fas fa-users me-2"></i>Team Members
          </Link>
          <Link to="/activities/new" className="btn btn-primary">
            <i className="fas fa-plus me-2"></i>New Activity
          </Link>
        </div>
      </div>

      <Row className="g-3 mb-4">
        <Col md={3}>
          <div className="stat-card primary">
            <i className="fas fa-users stat-icon"></i>
            <div className="stat-value">{stats?.team?.total_members || 0}</div>
            <div className="stat-label">Team Members</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card success">
            <i className="fas fa-user-check stat-icon"></i>
            <div className="stat-value">{stats?.team?.active_today || 0}</div>
            <div className="stat-label">Active Today</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card warning">
            <i className="fas fa-clipboard-check stat-icon"></i>
            <div className="stat-value">{stats?.approvals?.total_pending || 0}</div>
            <div className="stat-label">Pending Approvals</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card info">
            <i className="fas fa-tasks stat-icon"></i>
            <div className="stat-value">{stats?.activities?.in_execution || 0}</div>
            <div className="stat-label">Active Activities</div>
          </div>
        </Col>
      </Row>

      <Row className="g-3 mb-4">
        <Col md={8}>
          <Card>
            <Card.Header className="d-flex justify-content-between">
              <span className="fw-bold"><i className="fas fa-clipboard-list me-2 text-warning"></i>Pending Approvals</span>
              <Badge bg="warning">{stats?.approvals?.total_pending || 0} pending</Badge>
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-around text-center">
                <div>
                  <div className="h4 mb-1 text-primary">{stats?.approvals?.reports || 0}</div>
                  <small className="text-muted">Reports</small>
                </div>
                <div>
                  <div className="h4 mb-1 text-success">{stats?.approvals?.activities || 0}</div>
                  <small className="text-muted">Activities</small>
                </div>
                <div>
                  <div className="h4 mb-1 text-info">{stats?.approvals?.leave || 0}</div>
                  <small className="text-muted">Leave</small>
                </div>
                <div>
                  <div className="h4 mb-1 text-warning">{stats?.approvals?.expenses || 0}</div>
                  <small className="text-muted">Expenses</small>
                </div>
              </div>
            </Card.Body>
          </Card>
        </Col>
        <Col md={4}>
          <Card>
            <Card.Header className="fw-bold">
              <i className="fas fa-chart-line me-2 text-primary"></i>Attendance Rate
            </Card.Header>
            <Card.Body className="text-center">
              <div className="display-4 text-primary mb-2">
                {stats?.team?.attendance_rate || 0}%
              </div>
              <ProgressBar 
                now={stats?.team?.attendance_rate || 0} 
                variant="primary"
                className="mb-2"
              />
              <small className="text-muted">
                {stats?.attendance?.week_present || 0} / {stats?.team?.total_members * 5} expected this week
              </small>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <Row className="g-3">
        <Col md={6}>
          <Card>
            <Card.Header className="d-flex justify-content-between">
              <span className="fw-bold"><i className="fas fa-users me-2 text-success"></i>Team Attendance Today</span>
              <Link to="/attendance/logs" className="btn btn-sm btn-outline-primary">View Logs</Link>
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-3">
                <span className="text-muted">Present</span>
                <span className="fw-bold text-success">{stats?.team?.active_today || 0}</span>
              </div>
              <div className="d-flex justify-content-between mb-3">
                <span className="text-muted">Late Arrivals</span>
                <span className="fw-bold text-warning">{stats?.attendance?.week_late || 0}</span>
              </div>
              <div className="d-flex justify-content-between">
                <span className="text-muted">Absent</span>
                <span className="fw-bold text-danger">
                  {(stats?.team?.total_members || 0) - (stats?.team?.active_today || 0)}
                </span>
              </div>
            </Card.Body>
          </Card>
        </Col>
        <Col md={6}>
          <Card>
            <Card.Header className="d-flex justify-content-between">
              <span className="fw-bold"><i className="fas fa-tasks me-2 text-info"></i>Activities Overview</span>
              <Link to="/activities" className="btn btn-sm btn-outline-primary">View All</Link>
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">In Execution</span>
                <span className="fw-bold">{stats?.activities?.in_execution || 0}</span>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Completed This Month</span>
                <span className="fw-bold text-success">{stats?.activities?.completed_this_month || 0}</span>
              </div>
              <div className="d-flex justify-content-between">
                <span className="text-muted">Pending Approval</span>
                <span className="fw-bold text-warning">{stats?.approvals?.activities || 0}</span>
              </div>
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default SupervisorDashboard;
