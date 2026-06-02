import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, Form, Button, Row, Col } from 'react-bootstrap';
import { reportsAPI } from '../../services/reports';
import { REPORT_TYPES } from '../../utils/constants';
import { toast } from 'react-toastify';

const ReportForm = () => {
  const navigate = useNavigate();
  const [saving, setSaving] = useState(false);
  const [formData, setFormData] = useState({
    report_type: 'weekly',
    title: '',
    summary: '',
    period_start: '',
    period_end: '',
    tasks_completed: '',
    challenges: '',
    achievements: '',
    next_week_plan: '',
    kpis_achieved: {},
    performance_analysis: '',
    recommendations: '',
    hours_worked: '',
    tasks_count: 0,
    meetings_attended: 0,
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      await reportsAPI.createReport(formData);
      toast.success('Report created successfully');
      navigate('/reports');
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to create report');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">New Report</h4>
          <p className="text-muted mb-0">Submit a new work report</p>
        </div>
        <Button variant="outline-secondary" onClick={() => navigate('/reports')}>
          <i className="fas fa-arrow-left me-2"></i>Back
        </Button>
      </div>

      <Form onSubmit={handleSubmit}>
        <Card className="mb-4">
          <Card.Header className="fw-bold">Report Details</Card.Header>
          <Card.Body>
            <Row className="g-3">
              <Col md={4}>
                <Form.Label>Report Type *</Form.Label>
                <Form.Select name="report_type" value={formData.report_type} onChange={handleChange} required>
                  {REPORT_TYPES.map(type => (
                    <option key={type.value} value={type.value}>{type.label}</option>
                  ))}
                </Form.Select>
              </Col>
              <Col md={8}>
                <Form.Label>Title *</Form.Label>
                <Form.Control name="title" value={formData.title} onChange={handleChange} required />
              </Col>
              <Col md={6}>
                <Form.Label>Period Start *</Form.Label>
                <Form.Control type="date" name="period_start" value={formData.period_start} onChange={handleChange} required />
              </Col>
              <Col md={6}>
                <Form.Label>Period End *</Form.Label>
                <Form.Control type="date" name="period_end" value={formData.period_end} onChange={handleChange} required />
              </Col>
              <Col md={12}>
                <Form.Label>Summary *</Form.Label>
                <Form.Control as="textarea" rows={3} name="summary" value={formData.summary} onChange={handleChange} required />
              </Col>
            </Row>
          </Card.Body>
        </Card>

        <Card className="mb-4">
          <Card.Header className="fw-bold">Content</Card.Header>
          <Card.Body>
            <Row className="g-3">
              <Col md={12}>
                <Form.Label>Tasks Completed *</Form.Label>
                <Form.Control as="textarea" rows={4} name="tasks_completed" value={formData.tasks_completed} onChange={handleChange} required />
              </Col>
              <Col md={12}>
                <Form.Label>Challenges</Form.Label>
                <Form.Control as="textarea" rows={3} name="challenges" value={formData.challenges} onChange={handleChange} />
              </Col>
              <Col md={12}>
                <Form.Label>Achievements</Form.Label>
                <Form.Control as="textarea" rows={3} name="achievements" value={formData.achievements} onChange={handleChange} />
              </Col>
              <Col md={12}>
                <Form.Label>Next Period Plan</Form.Label>
                <Form.Control as="textarea" rows={3} name="next_week_plan" value={formData.next_week_plan} onChange={handleChange} />
              </Col>
            </Row>
          </Card.Body>
        </Card>

        <div className="d-flex gap-2">
          <Button variant="primary" type="submit" disabled={saving}>
            {saving ? 'Saving...' : <><i className="fas fa-save me-2"></i>Save Report</>}
          </Button>
          <Button variant="outline-secondary" onClick={() => navigate('/reports')}>
            Cancel
          </Button>
        </div>
      </Form>
    </div>
  );
};

export default ReportForm;
