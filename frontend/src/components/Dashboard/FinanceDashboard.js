import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { dashboardAPI } from '../../services/dashboard';
import { Card, Row, Col, Badge, ProgressBar, Table } from 'react-bootstrap';

const FinanceDashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await dashboardAPI.getFinanceDashboard();
      setStats(response.data);
    } catch (error) {
      console.error('Failed to load finance dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="text-center py-5">
        <div className="loading-spinner mb-3" style={{ width: 40, height: 40 }}></div>
        <p className="text-muted">Loading finance dashboard...</p>
      </div>
    );
  }

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">Finance Dashboard</h4>
          <p className="text-muted mb-0">Financial overview and budget tracking</p>
        </div>
        <div className="d-flex gap-2">
          <Link to="/payments" className="btn btn-primary">
            <i className="fas fa-money-bill-wave me-2"></i>Payments
          </Link>
          <Link to="/budget" className="btn btn-outline-primary">
            <i className="fas fa-chart-pie me-2"></i>Budget
          </Link>
        </div>
      </div>

      <Row className="g-3 mb-4">
        <Col md={3}>
          <div className="stat-card primary">
            <i className="fas fa-money-bill-wave stat-icon"></i>
            <div className="stat-value">{stats?.payments?.total_this_month || 0}</div>
            <div className="stat-label">Payments (Month)</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card success">
            <i className="fas fa-check-circle stat-icon"></i>
            <div className="stat-value">{stats?.payments?.completed || 0}</div>
            <div className="stat-label">Completed</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card warning">
            <i className="fas fa-clock stat-icon"></i>
            <div className="stat-value">{stats?.payments?.pending_approval || 0}</div>
            <div className="stat-label">Pending Approval</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card info">
            <i className="fas fa-chart-line stat-icon"></i>
            <div className="stat-value">{stats?.payments?.total_amount || 'RWF 0'}</div>
            <div className="stat-label">Total Amount (Month)</div>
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
                <span className="text-muted">Total Allocated</span>
                <span className="fw-bold">{stats?.budget?.total_allocated || 'RWF 0'}</span>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Total Spent</span>
                <span className="fw-bold text-danger">{stats?.budget?.total_spent || 'RWF 0'}</span>
              </div>
              <div className="d-flex justify-content-between mb-3">
                <span className="text-muted">Total Remaining</span>
                <span className="fw-bold text-success">{stats?.budget?.total_remaining || 'RWF 0'}</span>
              </div>
              <ProgressBar 
                now={stats?.budget?.utilization || 0} 
                variant={stats?.budget?.utilization > 90 ? 'danger' : stats?.budget?.utilization > 75 ? 'warning' : 'success'}
              />
              <small className="text-muted">{stats?.budget?.utilization || 0}% utilized</small>
            </Card.Body>
          </Card>
        </Col>
        <Col md={6}>
          <Card>
            <Card.Header className="fw-bold">
              <i className="fas fa-list-check me-2 text-info"></i>Payment Status
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Pending</span>
                <Badge bg="warning">{stats?.payments?.pending || 0}</Badge>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Finance Review</span>
                <Badge bg="info">{stats?.payments?.finance_review || 0}</Badge>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Approved</span>
                <Badge bg="success">{stats?.payments?.approved || 0}</Badge>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Processing</span>
                <Badge bg="primary">{stats?.payments?.processing || 0}</Badge>
              </div>
              <div className="d-flex justify-content-between">
                <span className="text-muted">Completed</span>
                <Badge bg="success">{stats?.payments?.completed || 0}</Badge>
              </div>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <Row className="g-3">
        <Col md={6}>
          <Card>
            <Card.Header className="fw-bold">
              <i className="fas fa-file-invoice-dollar me-2 text-success"></i>Expense Claims
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Pending</span>
                <span className="fw-bold text-warning">{stats?.expenses?.pending || 0}</span>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Pending Finance Review</span>
                <span className="fw-bold text-info">{stats?.expenses?.pending_finance || 0}</span>
              </div>
              <div className="d-flex justify-content-between">
                <span className="text-muted">Approved This Month</span>
                <span className="fw-bold text-success">{stats?.expenses?.approved_this_month || 0}</span>
              </div>
            </Card.Body>
          </Card>
        </Col>
        <Col md={6}>
          <Card>
            <Card.Header className="fw-bold">
              <i className="fas fa-tasks me-2 text-warning"></i>Activities Requiring Budget
            </Card.Header>
            <Card.Body>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Pending Budget Approval</span>
                <span className="fw-bold text-warning">{stats?.activities?.pending_budget || 0}</span>
              </div>
              <div className="d-flex justify-content-between mb-2">
                <span className="text-muted">Total Budget Pending</span>
                <span className="fw-bold">{stats?.activities?.total_budget_pending || 'RWF 0'}</span>
              </div>
              <div className="d-flex justify-content-between">
                <span className="text-muted">Activities Count</span>
                <span className="fw-bold">{stats?.activities?.count || 0}</span>
              </div>
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default FinanceDashboard;
