import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, Form, Button, Row, Col } from 'react-bootstrap';
import { activitiesAPI } from '../../services/activities';
import { ACTIVITY_TYPES, PRIORITY_LEVELS } from '../../utils/constants';
import { toast } from 'react-toastify';

const ActivityForm = () => {
  const navigate = useNavigate();
  const [saving, setSaving] = useState(false);
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    purpose: '',
    location: '',
    location_coordinates: '',
    start_date: '',
    end_date: '',
    priority: 'medium',
    activity_type: 'field_work',
    total_budget: '',
    requires_transport: false,
    staff_ids: [],
    budget_items: [],
  });

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({ ...prev, [name]: type === 'checkbox' ? checked : value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      await activitiesAPI.createActivity(formData);
      toast.success('Activity created successfully');
      navigate('/activities');
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to create activity');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">New Activity</h4>
          <p className="text-muted mb-0">Create a new activity with budget and staff</p>
        </div>
        <Button variant="outline-secondary" onClick={() => navigate('/activities')}>
          <i className="fas fa-arrow-left me-2"></i>Back
        </Button>
      </div>

      <Form onSubmit={handleSubmit}>
        <Card className="mb-4">
          <Card.Header className="fw-bold">Basic Information</Card.Header>
          <Card.Body>
            <Row className="g-3">
              <Col md={12}>
                <Form.Label>Title *</Form.Label>
                <Form.Control name="title" value={formData.title} onChange={handleChange} required />
              </Col>
              <Col md={12}>
                <Form.Label>Description *</Form.Label>
                <Form.Control as="textarea" rows={3} name="description" value={formData.description} onChange={handleChange} required />
              </Col>
              <Col md={12}>
                <Form.Label>Purpose *</Form.Label>
                <Form.Control as="textarea" rows={2} name="purpose" value={formData.purpose} onChange={handleChange} required />
              </Col>
              <Col md={6}>
                <Form.Label>Location *</Form.Label>
                <Form.Control name="location" value={formData.location} onChange={handleChange} required />
              </Col>
              <Col md={6}>
                <Form.Label>GPS Coordinates</Form.Label>
                <Form.Control name="location_coordinates" placeholder="lat,lon" value={formData.location_coordinates} onChange={handleChange} />
              </Col>
              <Col md={4}>
                <Form.Label>Start Date *</Form.Label>
                <Form.Control type="date" name="start_date" value={formData.start_date} onChange={handleChange} required />
              </Col>
              <Col md={4}>
                <Form.Label>End Date *</Form.Label>
                <Form.Control type="date" name="end_date" value={formData.end_date} onChange={handleChange} required />
              </Col>
              <Col md={4}>
                <Form.Label>Priority *</Form.Label>
                <Form.Select name="priority" value={formData.priority} onChange={handleChange} required>
                  {PRIORITY_LEVELS.map(p => (
                    <option key={p.value} value={p.value}>{p.label}</option>
                  ))}
                </Form.Select>
              </Col>
              <Col md={6}>
                <Form.Label>Activity Type *</Form.Label>
                <Form.Select name="activity_type" value={formData.activity_type} onChange={handleChange} required>
                  {ACTIVITY_TYPES.map(t => (
                    <option key={t.value} value={t.value}>{t.label}</option>
                  ))}
                </Form.Select>
              </Col>
              <Col md={6}>
                <Form.Label>Total Budget (RWF) *</Form.Label>
                <Form.Control type="number" name="total_budget" value={formData.total_budget} onChange={handleChange} required />
              </Col>
              <Col md={12}>
                <Form.Check
                  type="checkbox"
                  label="Requires Transport"
                  name="requires_transport"
                  checked={formData.requires_transport}
                  onChange={handleChange}
                />
              </Col>
            </Row>
          </Card.Body>
        </Card>

        <div className="d-flex gap-2">
          <Button variant="primary" type="submit" disabled={saving}>
            {saving ? 'Saving...' : <><i className="fas fa-save me-2"></i>Create Activity</>}
          </Button>
          <Button variant="outline-secondary" onClick={() => navigate('/activities')}>
            Cancel
          </Button>
        </div>
      </Form>
    </div>
  );
};

export default ActivityForm;
