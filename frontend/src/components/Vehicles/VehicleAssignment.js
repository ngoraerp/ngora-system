import React, { useState, useEffect } from 'react';
import { Card, Form, Button, Row, Col, Alert, Badge } from 'react-bootstrap';
import { vehiclesAPI } from '../../services/vehicles';
import { toast } from 'react-toastify';

const VehicleAssignment = () => {
  const [vehicles, setVehicles] = useState([]);
  const [drivers, setDrivers] = useState([]);
  const [activities, setActivities] = useState([]);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [formData, setFormData] = useState({
    activity_id: '',
    required_capacity: 1,
    vehicle_category: 'pool',
    preferred_fuel_type: '',
    start_time: '',
    end_time: '',
    location: '',
  });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [vRes, dRes] = await Promise.all([
        vehiclesAPI.getAvailableVehicles(),
        vehiclesAPI.getAvailableDrivers(),
      ]);
      setVehicles(vRes.data);
      setDrivers(dRes.data);
    } catch (error) {
      console.error('Failed to fetch data:', error);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleAutoAssign = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);
    try {
      const response = await vehiclesAPI.autoAssign(formData);
      setResult(response.data);
      toast.success('Vehicle and driver assigned successfully');
      fetchData();
    } catch (error) {
      toast.error(error.response?.data?.error || 'Failed to assign vehicle');
      setResult({ error: error.response?.data?.error || 'Assignment failed' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">Vehicle Assignment</h4>
          <p className="text-muted mb-0">Auto-assign vehicles and drivers to activities</p>
        </div>
      </div>

      <Row className="g-3">
        <Col md={6}>
          <Card>
            <Card.Header className="fw-bold">Auto-Assignment</Card.Header>
            <Card.Body>
              <Form onSubmit={handleAutoAssign}>
                <Row className="g-3">
                  <Col md={12}>
                    <Form.Label>Activity ID *</Form.Label>
                    <Form.Control name="activity_id" value={formData.activity_id} onChange={handleChange} required />
                  </Col>
                  <Col md={6}>
                    <Form.Label>Required Capacity</Form.Label>
                    <Form.Control type="number" min={1} name="required_capacity" value={formData.required_capacity} onChange={handleChange} />
                  </Col>
                  <Col md={6}>
                    <Form.Label>Vehicle Category</Form.Label>
                    <Form.Select name="vehicle_category" value={formData.vehicle_category} onChange={handleChange}>
                      <option value="pool">Pool Vehicle</option>
                      <option value="executive">Executive Vehicle</option>
                      <option value="field">Field Vehicle</option>
                      <option value="emergency">Emergency Vehicle</option>
                    </Form.Select>
                  </Col>
                  <Col md={6}>
                    <Form.Label>Start Time *</Form.Label>
                    <Form.Control type="datetime-local" name="start_time" value={formData.start_time} onChange={handleChange} required />
                  </Col>
                  <Col md={6}>
                    <Form.Label>End Time *</Form.Label>
                    <Form.Control type="datetime-local" name="end_time" value={formData.end_time} onChange={handleChange} required />
                  </Col>
                  <Col md={12}>
                    <Form.Label>Location</Form.Label>
                    <Form.Control name="location" value={formData.location} onChange={handleChange} />
                  </Col>
                  <Col md={12}>
                    <Button variant="primary" type="submit" disabled={loading} className="w-100">
                      {loading ? (
                        <><span className="loading-spinner me-2"></span>Assigning...</>
                      ) : (
                        <><i className="fas fa-magic me-2"></i>Auto-Assign Vehicle & Driver</>
                      )}
                    </Button>
                  </Col>
                </Row>
              </Form>
            </Card.Body>
          </Card>

          {result && !result.error && (
            <Card className="mt-3 border-success">
              <Card.Header className="bg-success text-white fw-bold">
                <i className="fas fa-check-circle me-2"></i>Assignment Successful
              </Card.Header>
              <Card.Body>
                <Alert variant="success">
                  <p className="mb-1"><strong>Vehicle:</strong> {result.assignment?.vehicle_details?.registration_number}</p>
                  <p className="mb-1"><strong>Driver:</strong> {result.assignment?.driver_name}</p>
                  <p className="mb-0"><strong>Score:</strong> {result.vehicle_score}</p>
                </Alert>
              </Card.Body>
            </Card>
          )}

          {result?.error && (
            <Alert variant="danger" className="mt-3">
              <i className="fas fa-exclamation-circle me-2"></i>{result.error}
            </Alert>
          )}
        </Col>

        <Col md={6}>
          <Card className="mb-3">
            <Card.Header className="fw-bold">
              <i className="fas fa-car me-2 text-primary"></i>Available Vehicles ({vehicles.length})
            </Card.Header>
            <Card.Body>
              {vehicles.length === 0 ? (
                <p className="text-muted text-center py-3">No vehicles currently available</p>
              ) : (
                <div className="list-group">
                  {vehicles.slice(0, 5).map((v, idx) => (
                    <div key={idx} className="list-group-item d-flex justify-content-between align-items-center">
                      <div>
                        <div className="fw-medium">{v.registration_number}</div>
                        <small className="text-muted">{v.make} {v.model} | {v.seating_capacity} seats</small>
                      </div>
                      <Badge bg="success">Available</Badge>
                    </div>
                  ))}
                </div>
              )}
            </Card.Body>
          </Card>

          <Card>
            <Card.Header className="fw-bold">
              <i className="fas fa-user-tie me-2 text-success"></i>Available Drivers ({drivers.length})
            </Card.Header>
            <Card.Body>
              {drivers.length === 0 ? (
                <p className="text-muted text-center py-3">No drivers currently available</p>
              ) : (
                <div className="list-group">
                  {drivers.slice(0, 5).map((d, idx) => (
                    <div key={idx} className="list-group-item d-flex justify-content-between align-items-center">
                      <div>
                        <div className="fw-medium">{d.full_name}</div>
                        <small className="text-muted">{d.license_type_display} | {d.years_experience} years exp</small>
                      </div>
                      <Badge bg="success">Available</Badge>
                    </div>
                  ))}
                </div>
              )}
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default VehicleAssignment;
