import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { dashboardAPI } from '../../services/dashboard';
import { Card, Row, Col, Badge, ProgressBar, Table } from 'react-bootstrap';

const CEODashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await dashboardAPI.getCEODashboard();
      setStats(response.data);
    } catch (error) {
      console.error('Failed to load CEO dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="text-center py-5">
        <div className="loading-spinner mb-3" style={{ width: 40, height: 40 }}></div>
        <p className="text-muted">Loading executive dashboard...</p>
      </div>
    );
  }

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">Executive Dashboard</h4>
          <p className="text-muted mb-0">Organization-wide overview and KPIs</p>
        </div>
        <div className="d-flex gap-2">
          <Link to="/employees" className="btn btn-outline-primary">
            <i className="fas fa-users me-2"></i>All Employees
          </Link>
          <Link to="/activities" className="btn btn-primary">
            <i className="fas fa-tasks me-2"></i>All Activities
          </Link>
        </div>
      </div>

      {/* Organization Stats */}
      <Row className="g-3 mb-4">
        <Col md={2}>
          <div className="stat-card primary">
            <i className="fas fa-users stat-icon"></i>
            <div className="stat-value">{stats?.organization?.total_employees || 0}</div>
            <div className="stat-label">Total Employees</div>
          </div>
        </Col>
        <Col md={2}>
          <div className="stat-card success">
            <i className="fas fa-user-check stat-icon"></i>
            <div className="stat-value">{stats?.organization?.active_employees || 0}</div>
            <div className="stat-label">Active Staff</div>
          </div>
        </Col>
        <Col md={2}>
          <div className="stat-card info">
            <i className="fas fa-building stat-icon"></i>
            <div className="stat-value">{stats?.organization?.departments || 0}</div>
            <div className="stat-label">Departments</div>
          </div>
        </Col>
        <Col md={2}>
          <div className="stat-card warning">
            <i className="fas fa-clipboard-check stat-icon"></i>
            <div className="stat-value">{stats?.pending_approvals?.total || 0}</div>
            <div className="stat-label">Pending Approvals</div>
          </div>
        </Col>
        <Col md={2}>
          <div className="stat-card danger">
            <i className="fas fa-exclamation-triangle stat-icon"></i>
            <div className="stat-value">{stats?.alerts?.total || 0}</div>
            <div className="stat-label">Alerts</div>
          </div>
        </Col>
        <Col md={2}>
          <div className="stat-card" style={{ background: 'linear-gradient(135deg, #9b59b6, #8e44ad)' }}>
            <i className="fas fa-chart-line stat-icon"></i>
            <div className="stat-value">{stats?.attendance?.rate || 0}%</div>
            <div className="stat-label">Attendance Rate</div>
          </div>
        </Col>
      </Row>

      {/* Financial Overview */}
      <Row className="g-3 mb-4">
        <Col md={4}>
          <Card>
            <Card.Header className="fw-bold">
              <i className="fas fa-money-bill-wave me-2 text-success"></i>Financial Overview
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Total Budget</span>
                <span className="fw-bold">{stats?.financial?.total_budget || 'RWF 0'}</span>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Total Spent</span>
                <span className="fw-bold text-danger">{stats?.financial?.total_spent || 'RWF 0'}</span>
              </div>
              <div className="d-flex justify-content-between mb-3">
                <span className="text-muted">Remaining</span>
                <span className="fw-bold text-success">{stats?.financial?.remaining || 'RWF 0'}</span>
              </div>
              <ProgressBar 
                now={stats?.financial?.utilization || 0} 
                variant={stats?.financial?.utilization > 90 ? 'danger' : stats?.financial?.utilization > 75 ? 'warning' : 'success'}
                className="mb-2"
              />
              <small className="text-muted">{stats?.financial?.utilization || 0}% utilized</small>
            </Card.Body>
          </Card>
        </Col>
        <Col md={4}>
          <Card>
            <Card.Header className="fw-bold">
              <i className="fas fa-tasks me-2 text-info"></i>Activities Overview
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
                <span className="text-muted">Completed (Month)</span>
                <span className="fw-bold text-success">{stats?.activities?.completed_this_month || 0}</span>
              </div>
              <div className="d-flex justify-content-between">
                <span className="text-muted">Pending Approval</span>
                <span className="fw-bold text-warning">{stats?.activities?.pending_approval || 0}</span>
              </div>
            </Card.Body>
          </Card>
        </Col>
        <Col md={4}>
          <Card>
            <Card.Header className="fw-bold">
              <i className="fas fa-file-alt me-2 text-primary"></i>Reports Overview
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Submitted (Month)</span>
                <span className="fw-bold">{stats?.reports?.total_this_month || 0}</span>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Pending Review</span>
                <span className="fw-bold text-warning">{stats?.reports?.pending_review || 0}</span>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Approved</span>
                <span className="fw-bold text-success">{stats?.reports?.approved || 0}</span>
              </div>
              <div className="d-flex justify-content-between">
                <span className="text-muted">Avg. Processing Time</span>
                <span className="fw-bold">{stats?.reports?.avg_processing_time || 'N/A'}</span>
              </div>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      {/* Pending Approvals by Level */}
      <Row className="g-3 mb-4">
        <Col md={12}>
          <Card>
            <Card.Header className="d-flex justify-content-between">
              <span className="fw-bold"><i className="fas fa-clipboard-check me-2 text-warning"></i>Pending Approvals by Level</span>
            </Card.Header>
            <Card.Body>
              <Row className="text-center">
                <Col md={3}>
                  <div className="p-3 border rounded">
                    <div className="h3 mb-1 text-primary">{stats?.pending_approvals?.supervisor || 0}</div>
                    <small className="text-muted">Supervisor Level</small>
                  </div>
                </Col>
                <Col md={3}>
                  <div className="p-3 border rounded">
                    <div className="h3 mb-1 text-info">{stats?.pending_approvals?.finance || 0}</div>
                    <small className="text-muted">Finance Level</small>
                  </div>
                </Col>
                <Col md={3}>
                  <div className="p-3 border rounded">
                    <div className="h3 mb-1 text-warning">{stats?.pending_approvals?.director || 0}</div>
                    <small className="text-muted">Director Level</small>
                  </div>
                </Col>
                <Col md={3}>
                  <div className="p-3 border rounded">
                    <div className="h3 mb-1 text-danger">{stats?.pending_approvals?.ceo || 0}</div>
                    <small className="text-muted">CEO Level</small>
                  </div>
                </Col>
              </Row>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      {/* Alerts & System Health */}
      <Row className="g-3">
        <Col md={6}>
          <Card>
            <Card.Header className="fw-bold text-danger">
              <i className="fas fa-exclamation-triangle me-2"></i>System Alerts
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Insurance Expiring (30 days)</span>
                <Badge bg="warning">{stats?.alerts?.insurance_expiring || 0}</Badge>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Driver Licenses Expiring</span>
                <Badge bg="warning">{stats?.alerts?.license_expiring || 0}</Badge>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Pending HR Approvals</span>
                <Badge bg="danger">{stats?.alerts?.pending_hr || 0}</Badge>
              </div>
              <div className="d-flex justify-content-between">
                <span className="text-muted">Vehicles Needing Maintenance</span>
                <Badge bg="warning">{stats?.alerts?.maintenance || 0}</Badge>
              </div>
            </Card.Body>
          </Card>
        </Col>
        <Col md={6}>
          <Card>
            <Card.Header className="fw-bold">
              <i className="fas fa-car me-2 text-info"></i>Fleet Status
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Total Vehicles</span>
                <span className="fw-bold">{stats?.vehicles?.total || 0}</span>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Available</span>
                <span className="fw-bold text-success">{stats?.vehicles?.available || 0}</span>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">In Use</span>
                <span className="fw-bold text-primary">{stats?.vehicles?.in_use || 0}</span>
              </div>
              <div className="d-flex justify-content-between">
                <span className="text-muted">Under Maintenance</span>
                <span className="fw-bold text-warning">{stats?.vehicles?.maintenance || 0}</span>
              </div>
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default CEODashboard;
