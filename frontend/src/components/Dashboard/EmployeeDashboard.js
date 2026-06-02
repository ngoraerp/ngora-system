import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { dashboardAPI } from '../../services/dashboard';
import { formatCurrency, formatNumber } from '../../utils/helpers';
import { Card, Row, Col, Badge, ProgressBar } from 'react-bootstrap';

const EmployeeDashboard = () => {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await dashboardAPI.getEmployeeDashboard();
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
        <p className="text-muted">Loading dashboard...</p>
      </div>
    );
  }

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">Welcome back, {user?.first_name}!</h4>
          <p className="text-muted mb-0">Here's your overview for today</p>
        </div>
        <div className="d-flex gap-2">
          <Link to="/attendance/check-in" className="btn btn-primary">
            <i className="fas fa-clock me-2"></i>Check In
          </Link>
          <Link to="/reports/new" className="btn btn-outline-primary">
            <i className="fas fa-file-alt me-2"></i>New Report
          </Link>
        </div>
      </div>

      <Row className="g-3 mb-4">
        <Col md={3}>
          <div className="stat-card primary">
            <i className="fas fa-clock stat-icon"></i>
            <div className="stat-value">{stats?.attendance?.week_present || 0}</div>
            <div className="stat-label">Days Present This Week</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card warning">
            <i className="fas fa-exclamation-triangle stat-icon"></i>
            <div className="stat-value">{stats?.attendance?.week_late || 0}</div>
            <div className="stat-label">Late Arrivals</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card success">
            <i className="fas fa-file-alt stat-icon"></i>
            <div className="stat-value">{stats?.reports?.pending || 0}</div>
            <div className="stat-label">Pending Reports</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card info">
            <i className="fas fa-tasks stat-icon"></i>
            <div className="stat-value">{stats?.activities?.active || 0}</div>
            <div className="stat-label">Active Activities</div>
          </div>
        </Col>
      </Row>

      <Row className="g-3">
        <Col md={6}>
          <Card>
            <Card.Header className="d-flex justify-content-between align-items-center">
              <span className="fw-bold"><i className="fas fa-clock me-2 text-primary"></i>Today's Attendance</span>
              <Badge bg={stats?.attendance?.today_status === 'in_office' ? 'success' : 'warning'}>
                {stats?.attendance?.today_status || 'Not Checked In'}
              </Badge>
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-3">
                <span className="text-muted">Hours Worked (Week)</span>
                <span className="fw-bold">{stats?.attendance?.week_hours || 0} hrs</span>
              </div>
              <ProgressBar 
                now={Math.min((stats?.attendance?.week_hours || 0) / 40 * 100, 100)} 
                variant="primary"
                className="mb-2"
              />
              <small className="text-muted">Weekly target: 40 hours</small>
            </Card.Body>
          </Card>
        </Col>

        <Col md={6}>
          <Card>
            <Card.Header className="d-flex justify-content-between align-items-center">
              <span className="fw-bold"><i className="fas fa-calendar-alt me-2 text-success"></i>Leave Status</span>
              <Link to="/attendance/leave" className="btn btn-sm btn-outline-primary">Request Leave</Link>
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Leave Used (This Year)</span>
                <span className="fw-bold">{stats?.leave?.used_this_year || 0} days</span>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Pending Requests</span>
                <span className="fw-bold text-warning">{stats?.leave?.pending_requests || 0}</span>
              </div>
              <div className="d-flex justify-content-between">
                <span className="text-muted">Available Balance</span>
                <span className="fw-bold text-success">{21 - (stats?.leave?.used_this_year || 0)} days</span>
              </div>
            </Card.Body>
          </Card>
        </Col>

        <Col md={6}>
          <Card>
            <Card.Header className="d-flex justify-content-between align-items-center">
              <span className="fw-bold"><i className="fas fa-file-alt me-2 text-info"></i>Recent Reports</span>
              <Link to="/reports" className="btn btn-sm btn-outline-primary">View All</Link>
            </Card.Header>
            <Card.Body>
              {stats?.reports?.submitted_this_month > 0 ? (
                <div className="text-center py-3">
                  <div className="display-6 text-info">{stats.reports.submitted_this_month}</div>
                  <p className="text-muted">Reports submitted this month</p>
                </div>
              ) : (
                <div className="text-center py-3 text-muted">
                  <i className="fas fa-inbox fs-2 mb-2"></i>
                  <p>No reports submitted this month</p>
                  <Link to="/reports/new" className="btn btn-sm btn-primary">Submit Report</Link>
                </div>
              )}
            </Card.Body>
          </Card>
        </Col>

        <Col md={6}>
          <Card>
            <Card.Header className="d-flex justify-content-between align-items-center">
              <span className="fw-bold"><i className="fas fa-bell me-2 text-warning"></i>Notifications</span>
              <Badge bg="danger">{stats?.notifications?.unread || 0}</Badge>
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between align-items-center">
                <div>
                  <div className="fw-bold">{stats?.notifications?.unread || 0} unread</div>
                  <small className="text-muted">{stats?.notifications?.total || 0} total notifications</small>
                </div>
                <button className="btn btn-sm btn-outline-secondary">Mark All Read</button>
              </div>
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default EmployeeDashboard;
