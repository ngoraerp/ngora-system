import React, { useState, useEffect } from 'react';
import { Card, Row, Col, ProgressBar, Table, Badge } from 'react-bootstrap';
import { financeAPI } from '../../services/finance';
import { formatCurrency } from '../../utils/helpers';

const BudgetTracker = () => {
  const [budgets, setBudgets] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchBudgets();
  }, []);

  const fetchBudgets = async () => {
    setLoading(true);
    try {
      const response = await financeAPI.getDepartmentBudgets();
      setBudgets(response.data.results || response.data);
    } catch (error) {
      console.error('Failed to fetch budgets:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="text-center py-5">
        <div className="loading-spinner mb-3" style={{ width: 40, height: 40 }}></div>
        <p className="text-muted">Loading budget data...</p>
      </div>
    );
  }

  const totalAllocated = budgets.reduce((sum, b) => sum + (parseFloat(b.allocated_amount) || 0), 0);
  const totalSpent = budgets.reduce((sum, b) => sum + (parseFloat(b.spent_amount) || 0), 0);
  const totalRemaining = budgets.reduce((sum, b) => sum + (parseFloat(b.remaining_amount) || 0), 0);

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">Budget Tracker</h4>
          <p className="text-muted mb-0">Department budget allocation and utilization</p>
        </div>
      </div>

      <Row className="g-3 mb-4">
        <Col md={4}>
          <div className="stat-card primary">
            <i className="fas fa-money-bill-wave stat-icon"></i>
            <div className="stat-value">{formatCurrency(totalAllocated)}</div>
            <div className="stat-label">Total Allocated</div>
          </div>
        </Col>
        <Col md={4}>
          <div className="stat-card danger">
            <i className="fas fa-chart-line stat-icon"></i>
            <div className="stat-value">{formatCurrency(totalSpent)}</div>
            <div className="stat-label">Total Spent</div>
          </div>
        </Col>
        <Col md={4}>
          <div className="stat-card success">
            <i className="fas fa-piggy-bank stat-icon"></i>
            <div className="stat-value">{formatCurrency(totalRemaining)}</div>
            <div className="stat-label">Total Remaining</div>
          </div>
        </Col>
      </Row>

      <Card>
        <Card.Header className="fw-bold">Department Budgets</Card.Header>
        <Card.Body>
          <Table striped hover>
            <thead>
              <tr>
                <th>Department</th>
                <th>Period</th>
                <th>Allocated</th>
                <th>Spent</th>
                <th>Remaining</th>
                <th>Utilization</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {budgets.map((budget, idx) => {
                const utilization = parseFloat(budget.utilization_percentage) || 0;
                return (
                  <tr key={idx}>
                    <td className="fw-medium">{budget.department_name}</td>
                    <td>{budget.budget_period_name}</td>
                    <td>{formatCurrency(budget.allocated_amount)}</td>
                    <td className="text-danger">{formatCurrency(budget.spent_amount)}</td>
                    <td className="text-success">{formatCurrency(budget.remaining_amount)}</td>
                    <td style={{ width: '200px' }}>
                      <ProgressBar 
                        now={utilization} 
                        variant={utilization > 90 ? 'danger' : utilization > 75 ? 'warning' : 'success'}
                        label={`${utilization.toFixed(1)}%`}
                      />
                    </td>
                    <td>
                      <Badge bg={utilization > 90 ? 'danger' : utilization > 75 ? 'warning' : 'success'}>
                        {utilization > 90 ? 'Critical' : utilization > 75 ? 'Warning' : 'Good'}
                      </Badge>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </Table>
        </Card.Body>
      </Card>
    </div>
  );
};

export default BudgetTracker;
