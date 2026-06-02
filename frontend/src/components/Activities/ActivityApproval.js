import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, Button, Form, Row, Col, Badge, Alert, Table } from 'react-bootstrap';
import { activitiesAPI } from '../../services/activities';
import ApprovalChain from '../Common/ApprovalChain';
import StatusBadge from '../Common/StatusBadge';
import { useAuth } from '../../context/AuthContext';
import { formatDate, formatCurrency } from '../../utils/helpers';
import { toast } from 'react-toastify';

const ActivityApproval = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { hasRole, user } = useAuth();
  const [activity, setActivity] = useState(null);
  const [loading, setLoading] = useState(true);
  const [approvalAction, setApprovalAction] = useState('approve');
  const [approvalComments, setApprovalComments] = useState('');
  const [budgetApproved, setBudgetApproved] = useState('');
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    fetchActivity();
  }, [id]);

  const fetchActivity = async () => {
    setLoading(true);
    try {
      const response = await activitiesAPI.getActivity(id);
      setActivity(response.data);
      setBudgetApproved(response.data.total_budget);
    } catch (error) {
      console.error('Failed to fetch activity:', error);
      toast.error('Failed to load activity');
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async () => {
    if (!approvalComments && approvalAction !== 'approve') {
      toast.error('Comments are required for rejection');
      return;
    }

    setSubmitting(true);
    try {
      await activitiesAPI.approveActivity(id, {
        action: approvalAction,
        comments: approvalComments,
        budget_approved: budgetApproved,
      });
      toast.success(`Activity ${approvalAction}d successfully`);
      fetchActivity();
      setApprovalComments('');
    } catch (error) {
      toast.error(error.response?.data?.error || 'Failed to process approval');
    } finally {
      setSubmitting(false);
    }
  };

  const handleSubmit = async () => {
    try {
      await activitiesAPI.submitActivity(id);
      toast.success('Activity submitted for approval');
      fetchActivity();
    } catch (error) {
      toast.error('Failed to submit activity');
    }
  };

  const handleStartExecution = async () => {
    try {
      await activitiesAPI.startExecution(id);
      toast.success('Activity execution started');
      fetchActivity();
    } catch (error) {
      toast.error('Failed to start execution');
    }
  };

  const handleComplete = async () => {
    try {
      await activitiesAPI.completeActivity(id);
      toast.success('Activity marked as completed');
      fetchActivity();
    } catch (error) {
      toast.error('Failed to complete activity');
    }
  };

  if (loading) {
    return (
      <div className="text-center py-5">
        <div className="loading-spinner mb-3" style={{ width: 40, height: 40 }}></div>
        <p className="text-muted">Loading activity...</p>
      </div>
    );
  }

  if (!activity) {
    return (
      <div className="text-center py-5">
        <h5>Activity not found</h5>
        <Button variant="primary" className="mt-3" onClick={() => navigate('/activities')}>
          Back to Activities
        </Button>
      </div>
    );
  }

  const approvalSteps = [
    { label: 'Draft', completed: true, icon: 'fas fa-pen' },
    { label: 'Submitted', completed: activity.status !== 'draft', active: activity.status === 'draft', icon: 'fas fa-paper-plane' },
    { label: 'Supervisor', completed: ['finance_review', 'director_review', 'ceo_approval', 'approved', 'execution', 'completed'].includes(activity.status), active: activity.status === 'supervisor_review', rejected: activity.status === 'supervisor_rejected', icon: 'fas fa-user-tie' },
    { label: 'Finance', completed: ['director_review', 'ceo_approval', 'approved', 'execution', 'completed'].includes(activity.status), active: activity.status === 'finance_review', rejected: activity.status === 'finance_rejected', icon: 'fas fa-money-bill-wave' },
    { label: 'Director', completed: ['ceo_approval', 'approved', 'execution', 'completed'].includes(activity.status), active: activity.status === 'director_review', rejected: activity.status === 'director_rejected', icon: 'fas fa-user-shield' },
    { label: 'CEO', completed: ['approved', 'execution', 'completed'].includes(activity.status), active: activity.status === 'ceo_approval', rejected: activity.status === 'ceo_rejected', icon: 'fas fa-crown' },
    { label: 'Approved', completed: ['approved', 'execution', 'completed'].includes(activity.status), active: activity.status === 'approved', icon: 'fas fa-check' },
    { label: 'Execution', completed: ['execution', 'completed'].includes(activity.status), active: activity.status === 'execution', icon: 'fas fa-running' },
    { label: 'Completed', completed: activity.status === 'completed', active: false, icon: 'fas fa-flag-checkered' },
  ];

  const canApprove = 
    (activity.status === 'supervisor_review' && hasRole('supervisor') && activity.supervisor === user?.id) ||
    (activity.status === 'finance_review' && hasRole('finance_manager')) ||
    (activity.status === 'director_review' && hasRole('director')) ||
    (activity.status === 'ceo_approval' && hasRole('ceo'));

  const canSubmit = activity.status === 'draft' && activity.created_by === user?.id;
  const canStartExecution = activity.status === 'approved' && (activity.created_by === user?.id || hasRole('admin'));
  const canComplete = activity.status === 'execution' && (activity.created_by === user?.id || hasRole('admin'));

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">{activity.title}</h4>
          <p className="text-muted mb-0">
            {activity.activity_number} | {activity.activity_type_display} | {formatDate(activity.start_date)} - {formatDate(activity.end_date)}
          </p>
        </div>
        <div className="d-flex gap-2">
          <StatusBadge status={activity.status} />
          <Button variant="outline-secondary" onClick={() => navigate('/activities')}>
            <i className="fas fa-arrow-left me-2"></i>Back
          </Button>
        </div>
      </div>

      <Card className="mb-4">
        <Card.Body>
          <ApprovalChain steps={approvalSteps} />
        </Card.Body>
      </Card>

      <Row className="g-3">
        <Col md={8}>
          <Card className="mb-4">
            <Card.Header className="fw-bold">Activity Details</Card.Header>
            <Card.Body>
              <Row className="g-3">
                <Col md={6}>
                  <small className="text-muted d-block">Description</small>
                  <p>{activity.description}</p>
                </Col>
                <Col md={6}>
                  <small className="text-muted d-block">Purpose</small>
                  <p>{activity.purpose}</p>
                </Col>
                <Col md={6}>
                  <small className="text-muted d-block">Location</small>
                  <p><i className="fas fa-map-marker-alt me-2 text-danger"></i>{activity.location}</p>
                </Col>
                <Col md={6}>
                  <small className="text-muted d-block">Priority</small>
                  <Badge bg={activity.priority === 'urgent' ? 'danger' : activity.priority === 'high' ? 'warning' : 'info'}>
                    {activity.priority_display}
                  </Badge>
                </Col>
                <Col md={6}>
                  <small className="text-muted d-block">Total Budget</small>
                  <p className="fw-bold">{formatCurrency(activity.total_budget)}</p>
                </Col>
                <Col md={6}>
                  <small className="text-muted d-block">Requires Transport</small>
                  <p>{activity.requires_transport ? 'Yes' : 'No'}</p>
                </Col>
              </Row>
            </Card.Body>
          </Card>

          {activity.budget_items && activity.budget_items.length > 0 && (
            <Card className="mb-4">
              <Card.Header className="fw-bold">Budget Breakdown</Card.Header>
              <Card.Body>
                <Table striped hover>
                  <thead>
                    <tr>
                      <th>Item</th>
                      <th>Category</th>
                      <th>Qty</th>
                      <th>Unit Cost</th>
                      <th>Total</th>
                    </tr>
                  </thead>
                  <tbody>
                    {activity.budget_items.map((item, idx) => (
                      <tr key={idx}>
                        <td>{item.item_name}</td>
                        <td>{item.category_display}</td>
                        <td>{item.quantity}</td>
                        <td>{formatCurrency(item.unit_cost)}</td>
                        <td className="fw-bold">{formatCurrency(item.total_cost)}</td>
                      </tr>
                    ))}
                  </tbody>
                </Table>
              </Card.Body>
            </Card>
          )}

          {activity.approvals && activity.approvals.length > 0 && (
            <Card>
              <Card.Header className="fw-bold">Approval History</Card.Header>
              <Card.Body>
                {activity.approvals.map((approval, idx) => (
                  <div key={idx} className="mb-3 pb-3 border-bottom">
                    <div className="d-flex justify-content-between align-items-center mb-2">
                      <div>
                        <Badge bg={approval.action === 'approve' ? 'success' : approval.action === 'reject' ? 'danger' : 'warning'} className="me-2">
                          {approval.action_display}
                        </Badge>
                        <span className="fw-medium">{approval.approver_name}</span>
                        <span className="text-muted ms-2">({approval.approval_level_display})</span>
                      </div>
                      <small className="text-muted">{formatDate(approval.approved_at)}</small>
                    </div>
                    <p className="mb-1">{approval.comments}</p>
                    {approval.budget_approved && (
                      <small className="text-muted">Budget approved: {formatCurrency(approval.budget_approved)}</small>
                    )}
                  </div>
                ))}
              </Card.Body>
            </Card>
          )}
        </Col>

        <Col md={4}>
          <Card className="mb-4">
            <Card.Header className="fw-bold">Activity Info</Card.Header>
            <Card.Body>
              <div className="mb-3">
                <small className="text-muted d-block">Activity Number</small>
                <span className="fw-medium font-monospace">{activity.activity_number}</span>
              </div>
              <div className="mb-3">
                <small className="text-muted d-block">Status</small>
                <StatusBadge status={activity.status} />
              </div>
              <div className="mb-3">
                <small className="text-muted d-block">Created By</small>
                <span className="fw-medium">{activity.created_by_name}</span>
              </div>
              <div className="mb-3">
                <small className="text-muted d-block">Supervisor</small>
                <span className="fw-medium">{activity.supervisor_name || 'Not assigned'}</span>
              </div>
              <div className="mb-3">
                <small className="text-muted d-block">Completion</small>
                <div className="progress mb-1">
                  <div className="progress-bar" role="progressbar" style={{ width: `${activity.completion_percentage}%` }}>
                    {activity.completion_percentage}%
                  </div>
                </div>
              </div>
            </Card.Body>
          </Card>

          {canSubmit && (
            <Card className="mb-4">
              <Card.Header className="fw-bold">Actions</Card.Header>
              <Card.Body>
                <Button variant="primary" className="w-100" onClick={handleSubmit}>
                  <i className="fas fa-paper-plane me-2"></i>Submit for Approval
                </Button>
              </Card.Body>
            </Card>
          )}

          {canApprove && (
            <Card className="mb-4">
              <Card.Header className="fw-bold">Approval</Card.Header>
              <Card.Body>
                <Form>
                  <Form.Group className="mb-3">
                    <Form.Label>Action</Form.Label>
                    <Form.Select value={approvalAction} onChange={(e) => setApprovalAction(e.target.value)}>
                      <option value="approve">Approve</option>
                      <option value="reject">Reject</option>
                      <option value="request_changes">Request Changes</option>
                      <option value="forward">Forward</option>
                    </Form.Select>
                  </Form.Group>
                  {activity.status === 'finance_review' && (
                    <Form.Group className="mb-3">
                      <Form.Label>Budget Approved (RWF)</Form.Label>
                      <Form.Control 
                        type="number" 
                        value={budgetApproved} 
                        onChange={(e) => setBudgetApproved(e.target.value)} 
                      />
                    </Form.Group>
                  )}
                  <Form.Group className="mb-3">
                    <Form.Label>Comments {approvalAction !== 'approve' && <span className="text-danger">*</span>}</Form.Label>
                    <Form.Control as="textarea" rows={3} value={approvalComments} onChange={(e) => setApprovalComments(e.target.value)} />
                  </Form.Group>
                  <Button variant="primary" className="w-100" onClick={handleApprove} disabled={submitting}>
                    {submitting ? 'Processing...' : <><i className="fas fa-check me-2"></i>Submit</>}
                  </Button>
                </Form>
              </Card.Body>
            </Card>
          )}

          {canStartExecution && (
            <Card className="mb-4">
              <Card.Header className="fw-bold">Execution</Card.Header>
              <Card.Body>
                <Button variant="success" className="w-100" onClick={handleStartExecution}>
                  <i className="fas fa-play me-2"></i>Start Execution
                </Button>
              </Card.Body>
            </Card>
          )}

          {canComplete && (
            <Card className="mb-4">
              <Card.Header className="fw-bold">Completion</Card.Header>
              <Card.Body>
                <Button variant="success" className="w-100" onClick={handleComplete}>
                  <i className="fas fa-flag-checkered me-2"></i>Mark as Completed
                </Button>
              </Card.Body>
            </Card>
          )}
        </Col>
      </Row>
    </div>
  );
};

export default ActivityApproval;
