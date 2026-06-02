import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, Form, Button, Row, Col, Alert } from 'react-bootstrap';
import { hrAPI } from '../../services/hr';
import { toast } from 'react-toastify';

const EmployeeForm = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const isEditing = !!id;
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);
  const [departments, setDepartments] = useState([]);
  const [offices, setOffices] = useState([]);

  const [formData, setFormData] = useState({
    employee_number: '',
    first_name: '',
    last_name: '',
    other_names: '',
    date_of_birth: '',
    gender: '',
    national_id: '',
    passport_number: '',
    marital_status: '',
    phone_primary: '',
    phone_secondary: '',
    email_personal: '',
    address: '',
    emergency_contact_name: '',
    emergency_contact_phone: '',
    emergency_contact_relation: '',
    department: '',
    job_title: '',
    employment_type: 'full_time',
    date_joined: '',
    contract_end_date: '',
    salary_grade: '',
    basic_salary: '',
    bank_name: '',
    bank_account: '',
    primary_office: '',
    secondary_office: '',
  });

  useEffect(() => {
    fetchDepartments();
    fetchOffices();
    if (isEditing) {
      fetchEmployee();
    }
  }, [id]);

  const fetchDepartments = async () => {
    try {
      const response = await hrAPI.getDepartments();
      setDepartments(response.data.results || response.data);
    } catch (error) {
      console.error('Failed to fetch departments:', error);
    }
  };

  const fetchOffices = async () => {
    try {
      const response = await hrAPI.getOffices?.() || { data: [] };
      setOffices(response.data.results || response.data);
    } catch {
      // Offices might not be available
    }
  };

  const fetchEmployee = async () => {
    setLoading(true);
    try {
      const response = await hrAPI.getEmployee(id);
      const emp = response.data;
      setFormData({
        employee_number: emp.employee_number || '',
        first_name: emp.first_name || '',
        last_name: emp.last_name || '',
        other_names: emp.other_names || '',
        date_of_birth: emp.date_of_birth || '',
        gender: emp.gender || '',
        national_id: emp.national_id || '',
        passport_number: emp.passport_number || '',
        marital_status: emp.marital_status || '',
        phone_primary: emp.phone_primary || '',
        phone_secondary: emp.phone_secondary || '',
        email_personal: emp.email_personal || '',
        address: emp.address || '',
        emergency_contact_name: emp.emergency_contact_name || '',
        emergency_contact_phone: emp.emergency_contact_phone || '',
        emergency_contact_relation: emp.emergency_contact_relation || '',
        department: emp.department || '',
        job_title: emp.job_title || '',
        employment_type: emp.employment_type || 'full_time',
        date_joined: emp.date_joined || '',
        contract_end_date: emp.contract_end_date || '',
        salary_grade: emp.salary_grade || '',
        basic_salary: emp.basic_salary || '',
        bank_name: emp.bank_name || '',
        bank_account: emp.bank_account || '',
        primary_office: emp.primary_office || '',
        secondary_office: emp.secondary_office || '',
      });
    } catch (error) {
      setError('Failed to load employee data');
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError(null);

    try {
      if (isEditing) {
        await hrAPI.updateEmployee(id, formData);
        toast.success('Employee updated successfully');
      } else {
        await hrAPI.createEmployee(formData);
        toast.success('Employee created successfully');
      }
      navigate('/employees');
    } catch (error) {
      setError(error.response?.data?.detail || 'Failed to save employee');
      toast.error('Failed to save employee');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="text-center py-5">
        <div className="loading-spinner mb-3" style={{ width: 40, height: 40 }}></div>
        <p className="text-muted">Loading employee data...</p>
      </div>
    );
  }

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">{isEditing ? 'Edit Employee' : 'New Employee'}</h4>
          <p className="text-muted mb-0">{isEditing ? 'Update employee information' : 'Create new employee record'}</p>
        </div>
        <Button variant="outline-secondary" onClick={() => navigate('/employees')}>
          <i className="fas fa-arrow-left me-2"></i>Back
        </Button>
      </div>

      {error && <Alert variant="danger">{error}</Alert>}

      <Form onSubmit={handleSubmit}>
        <Card className="mb-4">
          <Card.Header className="fw-bold">Personal Information</Card.Header>
          <Card.Body>
            <Row className="g-3">
              <Col md={4}>
                <Form.Label>Employee Number *</Form.Label>
                <Form.Control name="employee_number" value={formData.employee_number} onChange={handleChange} required />
              </Col>
              <Col md={4}>
                <Form.Label>First Name *</Form.Label>
                <Form.Control name="first_name" value={formData.first_name} onChange={handleChange} required />
              </Col>
              <Col md={4}>
                <Form.Label>Last Name *</Form.Label>
                <Form.Control name="last_name" value={formData.last_name} onChange={handleChange} required />
              </Col>
              <Col md={4}>
                <Form.Label>Other Names</Form.Label>
                <Form.Control name="other_names" value={formData.other_names} onChange={handleChange} />
              </Col>
              <Col md={4}>
                <Form.Label>Date of Birth *</Form.Label>
                <Form.Control type="date" name="date_of_birth" value={formData.date_of_birth} onChange={handleChange} required />
              </Col>
              <Col md={4}>
                <Form.Label>Gender *</Form.Label>
                <Form.Select name="gender" value={formData.gender} onChange={handleChange} required>
                  <option value="">Select...</option>
                  <option value="male">Male</option>
                  <option value="female">Female</option>
                  <option value="other">Other</option>
                </Form.Select>
              </Col>
              <Col md={4}>
                <Form.Label>National ID *</Form.Label>
                <Form.Control name="national_id" value={formData.national_id} onChange={handleChange} required />
              </Col>
              <Col md={4}>
                <Form.Label>Passport Number</Form.Label>
                <Form.Control name="passport_number" value={formData.passport_number} onChange={handleChange} />
              </Col>
              <Col md={4}>
                <Form.Label>Marital Status</Form.Label>
                <Form.Select name="marital_status" value={formData.marital_status} onChange={handleChange}>
                  <option value="">Select...</option>
                  <option value="single">Single</option>
                  <option value="married">Married</option>
                  <option value="divorced">Divorced</option>
                  <option value="widowed">Widowed</option>
                </Form.Select>
              </Col>
            </Row>
          </Card.Body>
        </Card>

        <Card className="mb-4">
          <Card.Header className="fw-bold">Contact Information</Card.Header>
          <Card.Body>
            <Row className="g-3">
              <Col md={4}>
                <Form.Label>Phone (Primary) *</Form.Label>
                <Form.Control name="phone_primary" value={formData.phone_primary} onChange={handleChange} required />
              </Col>
              <Col md={4}>
                <Form.Label>Phone (Secondary)</Form.Label>
                <Form.Control name="phone_secondary" value={formData.phone_secondary} onChange={handleChange} />
              </Col>
              <Col md={4}>
                <Form.Label>Email (Personal)</Form.Label>
                <Form.Control type="email" name="email_personal" value={formData.email_personal} onChange={handleChange} />
              </Col>
              <Col md={12}>
                <Form.Label>Address *</Form.Label>
                <Form.Control as="textarea" rows={2} name="address" value={formData.address} onChange={handleChange} required />
              </Col>
              <Col md={4}>
                <Form.Label>Emergency Contact Name *</Form.Label>
                <Form.Control name="emergency_contact_name" value={formData.emergency_contact_name} onChange={handleChange} required />
              </Col>
              <Col md={4}>
                <Form.Label>Emergency Contact Phone *</Form.Label>
                <Form.Control name="emergency_contact_phone" value={formData.emergency_contact_phone} onChange={handleChange} required />
              </Col>
              <Col md={4}>
                <Form.Label>Relation *</Form.Label>
                <Form.Control name="emergency_contact_relation" value={formData.emergency_contact_relation} onChange={handleChange} required />
              </Col>
            </Row>
          </Card.Body>
        </Card>

        <Card className="mb-4">
          <Card.Header className="fw-bold">Employment Details</Card.Header>
          <Card.Body>
            <Row className="g-3">
              <Col md={4}>
                <Form.Label>Department *</Form.Label>
                <Form.Select name="department" value={formData.department} onChange={handleChange} required>
                  <option value="">Select...</option>
                  {departments.map(dept => (
                    <option key={dept.id} value={dept.id}>{dept.name}</option>
                  ))}
                </Form.Select>
              </Col>
              <Col md={4}>
                <Form.Label>Job Title *</Form.Label>
                <Form.Control name="job_title" value={formData.job_title} onChange={handleChange} required />
              </Col>
              <Col md={4}>
                <Form.Label>Employment Type *</Form.Label>
                <Form.Select name="employment_type" value={formData.employment_type} onChange={handleChange} required>
                  <option value="full_time">Full Time</option>
                  <option value="part_time">Part Time</option>
                  <option value="contract">Contract</option>
                  <option value="intern">Intern</option>
                </Form.Select>
              </Col>
              <Col md={4}>
                <Form.Label>Date Joined *</Form.Label>
                <Form.Control type="date" name="date_joined" value={formData.date_joined} onChange={handleChange} required />
              </Col>
              <Col md={4}>
                <Form.Label>Contract End Date</Form.Label>
                <Form.Control type="date" name="contract_end_date" value={formData.contract_end_date} onChange={handleChange} />
              </Col>
              <Col md={4}>
                <Form.Label>Salary Grade</Form.Label>
                <Form.Control name="salary_grade" value={formData.salary_grade} onChange={handleChange} />
              </Col>
              <Col md={4}>
                <Form.Label>Basic Salary</Form.Label>
                <Form.Control type="number" name="basic_salary" value={formData.basic_salary} onChange={handleChange} />
              </Col>
              <Col md={4}>
                <Form.Label>Bank Name</Form.Label>
                <Form.Control name="bank_name" value={formData.bank_name} onChange={handleChange} />
              </Col>
              <Col md={4}>
                <Form.Label>Bank Account</Form.Label>
                <Form.Control name="bank_account" value={formData.bank_account} onChange={handleChange} />
              </Col>
              <Col md={6}>
                <Form.Label>Primary Office</Form.Label>
                <Form.Select name="primary_office" value={formData.primary_office} onChange={handleChange}>
                  <option value="">Select...</option>
                  {offices.map(office => (
                    <option key={office.id} value={office.id}>{office.name}</option>
                  ))}
                </Form.Select>
              </Col>
              <Col md={6}>
                <Form.Label>Secondary Office</Form.Label>
                <Form.Select name="secondary_office" value={formData.secondary_office} onChange={handleChange}>
                  <option value="">Select...</option>
                  {offices.map(office => (
                    <option key={office.id} value={office.id}>{office.name}</option>
                  ))}
                </Form.Select>
              </Col>
            </Row>
          </Card.Body>
        </Card>

        <div className="d-flex gap-2">
          <Button variant="primary" type="submit" disabled={saving}>
            {saving ? (
              <><span className="loading-spinner me-2"></span>Saving...</>
            ) : (
              <><i className="fas fa-save me-2"></i>{isEditing ? 'Update' : 'Create'} Employee</>
            )}
          </Button>
          <Button variant="outline-secondary" onClick={() => navigate('/employees')}>
            Cancel
          </Button>
        </div>
      </Form>
    </div>
  );
};

export default EmployeeForm;
