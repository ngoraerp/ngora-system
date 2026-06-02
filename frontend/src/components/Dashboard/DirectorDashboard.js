import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { dashboardAPI } from '../../services/dashboard';
import { Card, Row, Col, Badge, ProgressBar } from 'react-bootstrap';

const DirectorDashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await dashboardAPI.getDirectorDashboard();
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
        <p className="text-muted">Loading director dashboard...</p>
      </div>
    );
  }

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">Director Dashboard</h4>
          <p className="text-muted mb-0">{stats?.department?.name} Department Overview</p>
        </div>
      </div>

      <Row className="g-3 mb-4">
        <Col md={3}>
          <div className="stat-card primary">
            <i className="fas fa-users stat-icon"></i>
            <div className="stat-value">{stats?.department?.employee_count || 0}</div>
            <div className="stat-label">Department Staff</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card success">
            <i className="fas fa-user-check stat-icon"></i>
            <div className="stat-value">{stats?.attendance?.present_today || 0}</div>
            <div className="stat-label">Present Today</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card warning">
            <i className="fas fa-money-bill-wave stat-icon"></i>
            <div className="stat-value">{stats?.budget?.utilization || 0}%</div>
            <div className="stat-label">Budget Utilization</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card info">
            <i className="fas fa-file-alt stat-icon"></i>
            <div className="stat-value">{stats?.reports?.pending_review || 0}</div>
            <div className="stat-label">Pending Reviews</div>
          </div>
        </Col>
      </Row>

      <Row className="g-3 mb-4">
        <Col md={6}>
          <Card>
            <Card.Header className="fw-bold">
              <i className="fas fa-chart-pie me-2 text-primary"></i>Budget Overview
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Allocated</span>
                <span className="fw-bold">{stats?.budget?.allocated || 'RWF 0'}</span>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Spent</span>
                <span className="fw-bold text-danger">{stats?.budget?.spent || 'RWF 0'}</span>
              </div>
              <div className="d-flex justify-content-between mb-3">
                <span className="text-muted">Remaining</span>
                <span className="fw-bold text-success">{stats?.budget?.remaining || 'RWF 0'}</span>
              </div>
              <ProgressBar 
                now={stats?.budget?.utilization || 0} 
                variant={stats?.budget?.utilization > 90 ? 'danger' : stats?.budget?.utilization > 75 ? 'warning' : 'success'}
              />
            </Card.Body>
          </Card>
        </Col>
        <Col md={6}>
          <Card>
            <Card.Header className="fw-bold">
              <i className="fas fa-tasks me-2 text-info"></i>Department Activities
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Total Activities</span>
                <span className="fw-bold">{stats?.activities?.total || 0}</span>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">In Execution</span>
                <span className="fw-bold text-primary">{stats?.activities?.in_execution || 0}</span>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Completed This Month</span>
                <span className="fw-bold text-success">{stats?.activities?.completed_this_month || 0}</span>
              </div>
              <div className="d-flex justify-content-between">
                <span className="text-muted">Pending Your Approval</span>
                <span className="fw-bold text-warning">{stats?.activities?.pending_approval || 0}</span>
              </div>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <Row className="g-3">
        <Col md={6}>
          <Card>
            <Card.Header className="d-flex justify-content-between">
              <span className="fw-bold"><i className="fas fa-file-alt me-2 text-success"></i>Reports Overview</span>
              <Link to="/reports" className="btn btn-sm btn-outline-primary">View All</Link>
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Submitted This Month</span>
                <span className="fw-bold">{stats?.reports?.total_this_month || 0}</span>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Pending Review</span>
                <span className="fw-bold text-warning">{stats?.reports?.pending_review || 0}</span>
              </div>
              <div className="d-flex justify-content-between">
                <span className="text-muted">Approved</span>
                <span className="fw-bold text-success">{stats?.reports?.approved || 0}</span>
              </div>
            </Card.Body>
          </Card>
        </Col>
        <Col md={6}>
          <Card>
            <Card.Header className="fw-bold">
              <i className="fas fa-user-clock me-2 text-warning"></i>Attendance Summary
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Attendance Rate</span>
                <span className="fw-bold">{stats?.attendance?.attendance_rate || 0}%</span>
              </div>
              <ProgressBar 
                now={stats?.attendance?.attendance_rate || 0} 
                variant="success"
                className="mb-3"
              />
              <div className="d-flex justify-content-between">
                <span className="text-muted">Active Employees</span>
                <span className="fw-bold text-success">{stats?.department?.active_employees || 0}</span>
              </div>
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default DirectorDashboard;
