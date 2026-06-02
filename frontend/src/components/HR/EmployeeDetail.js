import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { Card, Row, Col, Badge, Button, Tab, Tabs, Table } from 'react-bootstrap';
import { hrAPI } from '../../services/hr';
import { useAuth } from '../../context/AuthContext';
import { formatDate, formatCurrency, getStatusBadge } from '../../utils/helpers';
import { toast } from 'react-toastify';

const EmployeeDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { hasRole } = useAuth();
  const [employee, setEmployee] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    fetchEmployee();
  }, [id]);

  const fetchEmployee = async () => {
    setLoading(true);
    try {
      const response = await hrAPI.getEmployee(id);
      setEmployee(response.data);
    } catch (error) {
      console.error('Failed to fetch employee:', error);
      toast.error('Failed to load employee details');
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async (action, notes = '') => {
    try {
      await hrAPI.approveEmployee(id, { action, notes });
      toast.success(`Employee ${action}d successfully`);
      fetchEmployee();
    } catch (error) {
      toast.error(`Failed to ${action} employee`);
    }
  };

  if (loading) {
    return (
      <div className="text-center py-5">
        <div className="loading-spinner mb-3" style={{ width: 40, height: 40 }}></div>
        <p className="text-muted">Loading employee details...</p>
      </div>
    );
  }

  if (!employee) {
    return (
      <div className="text-center py-5">
        <i className="fas fa-user-slash fs-1 text-muted mb-3"></i>
        <h5>Employee not found</h5>
        <Button variant="primary" className="mt-3" onClick={() => navigate('/employees')}>
          Back to Employees
        </Button>
      </div>
    );
  }

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">{employee.full_name}</h4>
          <p className="text-muted mb-0">{employee.employee_number} | {employee.job_title}</p>
        </div>
        <div className="d-flex gap-2">
          {(hasRole('hr_manager') || hasRole('admin')) && employee.approval_status === 'draft' && (
            <>
              <Button variant="success" onClick={() => handleApprove('approve')}>
                <i className="fas fa-check me-2"></i>Approve
              </Button>
              <Button variant="danger" onClick={() => handleApprove('reject', 'Rejected by HR Manager')}>
                <i className="fas fa-times me-2"></i>Reject
              </Button>
            </>
          )}
          <Link to={`/employees/${id}/edit`} className="btn btn-outline-primary">
            <i className="fas fa-edit me-2"></i>Edit
          </Link>
          <Button variant="outline-secondary" onClick={() => navigate('/employees')}>
            <i className="fas fa-arrow-left me-2"></i>Back
          </Button>
        </div>
      </div>

      <Row className="g-3 mb-4">
        <Col md={3}>
          <div className="stat-card primary">
            <i className="fas fa-id-card stat-icon"></i>
            <div className="stat-value">{employee.employee_number}</div>
            <div className="stat-label">Employee Number</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card success">
            <i className="fas fa-building stat-icon"></i>
            <div className="stat-value">{employee.department_name || 'N/A'}</div>
            <div className="stat-label">Department</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card info">
            <i className="fas fa-calendar stat-icon"></i>
            <div className="stat-value">{formatDate(employee.date_joined)}</div>
            <div className="stat-label">Date Joined</div>
          </div>
        </Col>
        <Col md={3}>
          <div className="stat-card warning">
            <i className="fas fa-money-bill-wave stat-icon"></i>
            <div className="stat-value">{formatCurrency(employee.total_salary)}</div>
            <div className="stat-label">Total Salary</div>
          </div>
        </Col>
      </Row>

      <Tabs activeKey={activeTab} onSelect={setActiveTab} className="mb-4">
        <Tab eventKey="overview" title="Overview">
          <Row className="g-3">
            <Col md={6}>
              <Card>
                <Card.Header className="fw-bold">Personal Information</Card.Header>
                <Card.Body>
                  <Table borderless size="sm">
                    <tbody>
                      <tr><td className="text-muted">Full Name</td><td className="fw-medium">{employee.full_name}</td></tr>
                      <tr><td className="text-muted">Gender</td><td>{employee.gender}</td></tr>
                      <tr><td className="text-muted">Date of Birth</td><td>{formatDate(employee.date_of_birth)}</td></tr>
                      <tr><td className="text-muted">National ID</td><td>{employee.national_id}</td></tr>
                      <tr><td className="text-muted">Passport</td><td>{employee.passport_number || 'N/A'}</td></tr>
                      <tr><td className="text-muted">Marital Status</td><td>{employee.marital_status || 'N/A'}</td></tr>
                    </tbody>
                  </Table>
                </Card.Body>
              </Card>
            </Col>
            <Col md={6}>
              <Card>
                <Card.Header className="fw-bold">Contact Information</Card.Header>
                <Card.Body>
                  <Table borderless size="sm">
                    <tbody>
                      <tr><td className="text-muted">Phone (Primary)</td><td>{employee.phone_primary}</td></tr>
                      <tr><td className="text-muted">Phone (Secondary)</td><td>{employee.phone_secondary || 'N/A'}</td></tr>
                      <tr><td className="text-muted">Email</td><td>{employee.email_personal || 'N/A'}</td></tr>
                      <tr><td className="text-muted">Address</td><td>{employee.address}</td></tr>
                      <tr><td className="text-muted">Emergency Contact</td><td>{employee.emergency_contact_name} ({employee.emergency_contact_phone})</td></tr>
                    </tbody>
                  </Table>
                </Card.Body>
              </Card>
            </Col>
            <Col md={6}>
              <Card>
                <Card.Header className="fw-bold">Employment Details</Card.Header>
                <Card.Body>
                  <Table borderless size="sm">
                    <tbody>
                      <tr><td className="text-muted">Job Title</td><td>{employee.job_title}</td></tr>
                      <tr><td className="text-muted">Department</td><td>{employee.department_name || 'N/A'}</td></tr>
                      <tr><td className="text-muted">Employment Type</td><td>{employee.employment_type}</td></tr>
                      <tr><td className="text-muted">Status</td><td><Badge bg={getStatusBadge(employee.employment_status)}>{employee.employment_status}</Badge></td></tr>
                      <tr><td className="text-muted">Approval Status</td><td><Badge bg={getStatusBadge(employee.approval_status)}>{employee.approval_status}</Badge></td></tr>
                      <tr><td className="text-muted">Supervisor</td><td>{employee.supervisor_name || 'N/A'}</td></tr>
                    </tbody>
                  </Table>
                </Card.Body>
              </Card>
            </Col>
            <Col md={6}>
              <Card>
                <Card.Header className="fw-bold">Office & Salary</Card.Header>
                <Card.Body>
                  <Table borderless size="sm">
                    <tbody>
                      <tr><td className="text-muted">Primary Office</td><td>{employee.primary_office_name || 'N/A'}</td></tr>
                      <tr><td className="text-muted">Secondary Office</td><td>{employee.secondary_office_name || 'N/A'}</td></tr>
                      <tr><td className="text-muted">Salary Grade</td><td>{employee.salary_grade || 'N/A'}</td></tr>
                      <tr><td className="text-muted">Basic Salary</td><td>{formatCurrency(employee.basic_salary)}</td></tr>
                      <tr><td className="text-muted">Total Salary</td><td className="fw-bold">{formatCurrency(employee.total_salary)}</td></tr>
                      <tr><td className="text-muted">Bank</td><td>{employee.bank_name || 'N/A'}</td></tr>
                    </tbody>
                  </Table>
                </Card.Body>
              </Card>
            </Col>
          </Row>
        </Tab>
        <Tab eventKey="documents" title="Documents">
          <Card>
            <Card.Body>
              {employee.documents && employee.documents.length > 0 ? (
                <Table>
                  <thead>
                    <tr>
                      <th>Document Type</th>
                      <th>Title</th>
                      <th>Uploaded By</th>
                      <th>Date</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {employee.documents.map((doc, idx) => (
                      <tr key={idx}>
                        <td>{doc.document_type}</td>
                        <td>{doc.title}</td>
                        <td>{doc.uploaded_by_name}</td>
                        <td>{formatDate(doc.uploaded_at)}</td>
                        <td>
                          <a href={doc.file_url} target="_blank" rel="noopener noreferrer" className="btn btn-sm btn-outline-primary">
                            <i className="fas fa-download"></i>
                          </a>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </Table>
              ) : (
                <div className="text-center py-4 text-muted">
                  <i className="fas fa-folder-open fs-2 mb-2"></i>
                  <p>No documents uploaded</p>
                </div>
              )}
            </Card.Body>
          </Card>
        </Tab>
      </Tabs>
    </div>
  );
};

export default EmployeeDetail;
