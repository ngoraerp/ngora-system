import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, Button, Form, Row, Col, Badge, Alert } from 'react-bootstrap';
import { reportsAPI } from '../../services/reports';
import ApprovalChain from '../Common/ApprovalChain';
import StatusBadge from '../Common/StatusBadge';
import { useAuth } from '../../context/AuthContext';
import { formatDate, formatDateTime } from '../../utils/helpers';
import { toast } from 'react-toastify';

const ReportReview = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { hasRole, user } = useAuth();
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [reviewAction, setReviewAction] = useState('approve');
  const [reviewComments, setReviewComments] = useState('');
  const [reviewRating, setReviewRating] = useState(3);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    fetchReport();
  }, [id]);

  const fetchReport = async () => {
    setLoading(true);
    try {
      const response = await reportsAPI.getReport(id);
      setReport(response.data);
    } catch (error) {
      console.error('Failed to fetch report:', error);
      toast.error('Failed to load report');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitReview = async () => {
    if (!reviewComments && reviewAction !== 'approve') {
      toast.error('Comments are required for rejection or changes');
      return;
    }

    setSubmitting(true);
    try {
      await reportsAPI.reviewReport(id, {
        action: reviewAction,
        comments: reviewComments,
        rating: reviewRating,
      });
      toast.success(`Report ${reviewAction}d successfully`);
      fetchReport();
      setReviewComments('');
    } catch (error) {
      toast.error(error.response?.data?.error || 'Failed to submit review');
    } finally {
      setSubmitting(false);
    }
  };

  const handleSubmit = async () => {
    try {
      await reportsAPI.submitReport(id);
      toast.success('Report submitted for review');
      fetchReport();
    } catch (error) {
      toast.error('Failed to submit report');
    }
  };

  if (loading) {
    return (
      <div className="text-center py-5">
        <div className="loading-spinner mb-3" style={{ width: 40, height: 40 }}></div>
        <p className="text-muted">Loading report...</p>
      </div>
    );
  }

  if (!report) {
    return (
      <div className="text-center py-5">
        <h5>Report not found</h5>
        <Button variant="primary" className="mt-3" onClick={() => navigate('/reports')}>
          Back to Reports
        </Button>
      </div>
    );
  }

  const approvalSteps = [
    { label: 'Draft', completed: true, active: false, icon: 'fas fa-pen' },
    { label: 'Submitted', completed: report.status !== 'draft', active: report.status === 'submitted', icon: 'fas fa-paper-plane' },
    { label: 'Supervisor', completed: ['supervisor_review', 'director_review', 'ceo_approval', 'approved', 'archived'].includes(report.status), active: report.status === 'submitted', rejected: report.status === 'supervisor_rejected', icon: 'fas fa-user-tie' },
    { label: 'Director', completed: ['director_review', 'ceo_approval', 'approved', 'archived'].includes(report.status), active: report.status === 'supervisor_review', rejected: report.status === 'director_rejected', icon: 'fas fa-user-shield' },
    { label: 'CEO', completed: ['ceo_approval', 'approved', 'archived'].includes(report.status), active: report.status === 'director_review', rejected: report.status === 'ceo_rejected', icon: 'fas fa-crown' },
    { label: 'Approved', completed: ['approved', 'archived'].includes(report.status), active: report.status === 'ceo_approval', icon: 'fas fa-check' },
  ];

  const canReview = 
    (report.status === 'submitted' && hasRole('supervisor') && report.supervisor === user?.id) ||
    (report.status === 'supervisor_review' && hasRole('director')) ||
    (report.status === 'director_review' && hasRole('ceo'));

  const canSubmit = report.status === 'draft' && report.employee === user?.id;

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">{report.title}</h4>
          <p className="text-muted mb-0">
            {report.report_type_display} | {report.employee_name} | {formatDate(report.period_start)} - {formatDate(report.period_end)}
          </p>
        </div>
        <div className="d-flex gap-2">
          <StatusBadge status={report.status} />
          <Button variant="outline-secondary" onClick={() => navigate('/reports')}>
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
            <Card.Header className="fw-bold">Report Content</Card.Header>
            <Card.Body>
              <div className="mb-4">
                <h6 className="text-muted mb-2">Summary</h6>
                <p>{report.summary}</p>
              </div>
              <div className="mb-4">
                <h6 className="text-muted mb-2">Tasks Completed</h6>
                <p style={{ whiteSpace: 'pre-wrap' }}>{report.tasks_completed}</p>
              </div>
              {report.challenges && (
                <div className="mb-4">
                  <h6 className="text-muted mb-2">Challenges</h6>
                  <p>{report.challenges}</p>
                </div>
              )}
              {report.achievements && (
                <div className="mb-4">
                  <h6 className="text-muted mb-2">Achievements</h6>
                  <p>{report.achievements}</p>
                </div>
              )}
              {report.next_week_plan && (
                <div className="mb-4">
                  <h6 className="text-muted mb-2">Next Period Plan</h6>
                  <p>{report.next_week_plan}</p>
                </div>
              )}
            </Card.Body>
          </Card>

          {report.reviews && report.reviews.length > 0 && (
            <Card>
              <Card.Header className="fw-bold">Review History</Card.Header>
              <Card.Body>
                {report.reviews.map((review, idx) => (
                  <div key={idx} className="mb-3 pb-3 border-bottom">
                    <div className="d-flex justify-content-between align-items-center mb-2">
                      <div>
                        <Badge bg={review.action === 'approve' ? 'success' : review.action === 'reject' ? 'danger' : 'warning'} className="me-2">
                          {review.action_display}
                        </Badge>
                        <span className="fw-medium">{review.reviewer_name}</span>
                        <span className="text-muted ms-2">({review.review_level_display})</span>
                      </div>
                      <small className="text-muted">{formatDateTime(review.reviewed_at)}</small>
                    </div>
                    <p className="mb-1">{review.comments}</p>
                    {review.rating && (
                      <div className="text-warning">
                        {[...Array(5)].map((_, i) => (
                          <i key={i} className={`fas fa-star${i < review.rating ? '' : '-half-alt text-muted'}`}></i>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </Card.Body>
            </Card>
          )}
        </Col>

        <Col md={4}>
          <Card className="mb-4">
            <Card.Header className="fw-bold">Report Info</Card.Header>
            <Card.Body>
              <div className="mb-3">
                <small className="text-muted d-block">Status</small>
                <StatusBadge status={report.status} />
              </div>
              <div className="mb-3">
                <small className="text-muted d-block">Employee</small>
                <span className="fw-medium">{report.employee_name}</span>
              </div>
              <div className="mb-3">
                <small className="text-muted d-block">Department</small>
                <span className="fw-medium">{report.department || 'N/A'}</span>
              </div>
              <div className="mb-3">
                <small className="text-muted d-block">Period</small>
                <span className="fw-medium">{formatDate(report.period_start)} - {formatDate(report.period_end)}</span>
              </div>
              <div className="mb-3">
                <small className="text-muted d-block">Submitted</small>
                <span className="fw-medium">{report.submitted_at ? formatDateTime(report.submitted_at) : 'Not submitted'}</span>
              </div>
              <div className="mb-3">
                <small className="text-muted d-block">Current Reviewer</small>
                <span className="fw-medium text-primary">{report.current_reviewer || 'None'}</span>
              </div>
            </Card.Body>
          </Card>

          {canSubmit && (
            <Card className="mb-4">
              <Card.Header className="fw-bold">Actions</Card.Header>
              <Card.Body>
                <Button variant="primary" className="w-100" onClick={handleSubmit}>
                  <i className="fas fa-paper-plane me-2"></i>Submit for Review
                </Button>
              </Card.Body>
            </Card>
          )}

          {canReview && (
            <Card>
              <Card.Header className="fw-bold">Review</Card.Header>
              <Card.Body>
                <Form>
                  <Form.Group className="mb-3">
                    <Form.Label>Action</Form.Label>
                    <Form.Select value={reviewAction} onChange={(e) => setReviewAction(e.target.value)}>
                      <option value="approve">Approve</option>
                      <option value="reject">Reject</option>
                      <option value="request_changes">Request Changes</option>
                    </Form.Select>
                  </Form.Group>
                  <Form.Group className="mb-3">
                    <Form.Label>Rating (1-5)</Form.Label>
                    <Form.Range min={1} max={5} value={reviewRating} onChange={(e) => setReviewRating(parseInt(e.target.value))} />
                    <div className="text-center text-warning">
                      {[...Array(5)].map((_, i) => (
                        <i key={i} className={`fas fa-star${i < reviewRating ? '' : ' text-muted'}`}></i>
                      ))}
                    </div>
                  </Form.Group>
                  <Form.Group className="mb-3">
                    <Form.Label>Comments {reviewAction !== 'approve' && <span className="text-danger">*</span>}</Form.Label>
                    <Form.Control as="textarea" rows={3} value={reviewComments} onChange={(e) => setReviewComments(e.target.value)} />
                  </Form.Group>
                  <Button variant="primary" className="w-100" onClick={handleSubmitReview} disabled={submitting}>
                    {submitting ? 'Submitting...' : <><i className="fas fa-check me-2"></i>Submit Review</>}
                  </Button>
                </Form>
              </Card.Body>
            </Card>
          )}
        </Col>
      </Row>
    </div>
  );
};

export default ReportReview;
