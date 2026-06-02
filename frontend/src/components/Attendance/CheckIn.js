import React, { useState, useEffect } from 'react';
import { Card, Button, Alert, Spinner, Row, Col } from 'react-bootstrap';
import { useAuth } from '../../context/AuthContext';
import { attendanceAPI } from '../../services/attendance';
import { toast } from 'react-toastify';

const CheckIn = () => {
  const { user } = useAuth();
  const [location, setLocation] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [todayStatus, setTodayStatus] = useState(null);
  const [checkingIn, setCheckingIn] = useState(false);
  const [checkingOut, setCheckingOut] = useState(false);

  useEffect(() => {
    getLocation();
    checkTodayStatus();
  }, []);

  const getLocation = () => {
    if (!navigator.geolocation) {
      setError('Geolocation is not supported by your browser');
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        setLocation({
          latitude: position.coords.latitude,
          longitude: position.coords.longitude,
          accuracy: position.coords.accuracy,
          altitude: position.coords.altitude,
        });
        setError(null);
      },
      (err) => {
        setError(`Location error: ${err.message}`);
      },
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
    );
  };

  const checkTodayStatus = async () => {
    try {
      const response = await attendanceAPI.getMyAttendance({
        start_date: new Date().toISOString().split('T')[0],
        end_date: new Date().toISOString().split('T')[0],
      });
      if (response.data.length > 0) {
        setTodayStatus(response.data);
      }
    } catch (error) {
      console.error('Failed to check status:', error);
    }
  };

  const handleCheckIn = async () => {
    if (!location) {
      toast.error('Location not available. Please enable GPS.');
      return;
    }

    setCheckingIn(true);
    try {
      const response = await attendanceAPI.checkIn({
        latitude: location.latitude,
        longitude: location.longitude,
        accuracy: location.accuracy,
        altitude: location.altitude,
        device_type: 'web',
      });

      toast.success(`Check-in successful! Status: ${response.data.status}`);
      setTodayStatus([...(todayStatus || []), response.data.attendance]);
    } catch (error) {
      toast.error(error.response?.data?.error || 'Check-in failed');
    } finally {
      setCheckingIn(false);
    }
  };

  const handleCheckOut = async () => {
    if (!location) {
      toast.error('Location not available. Please enable GPS.');
      return;
    }

    setCheckingOut(true);
    try {
      const response = await attendanceAPI.checkOut({
        latitude: location.latitude,
        longitude: location.longitude,
        accuracy: location.accuracy,
        device_type: 'web',
      });

      toast.success(`Check-out successful! Hours worked: ${response.data.hours_worked}`);
      setTodayStatus([...(todayStatus || []), response.data.attendance]);
    } catch (error) {
      toast.error(error.response?.data?.error || 'Check-out failed');
    } finally {
      setCheckingOut(false);
    }
  };

  const hasCheckedIn = todayStatus?.some(s => s.check_type === 'check_in');
  const hasCheckedOut = todayStatus?.some(s => s.check_type === 'check_out');

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">Attendance Check-In/Out</h4>
          <p className="text-muted mb-0">GPS-based attendance tracking</p>
        </div>
      </div>

      <Row className="g-3">
        <Col md={6}>
          <Card>
            <Card.Header className="fw-bold">
              <i className="fas fa-map-marker-alt me-2 text-danger"></i>Current Location
            </Card.Header>
            <Card.Body>
              {error ? (
                <Alert variant="danger">
                  <i className="fas fa-exclamation-circle me-2"></i>{error}
                  <Button variant="outline-danger" size="sm" className="mt-2" onClick={getLocation}>
                    Retry Location
                  </Button>
                </Alert>
              ) : location ? (
                <div>
                  <div className="mb-3">
                    <div className="d-flex justify-content-between mb-2">
                      <span className="text-muted">Latitude</span>
                      <span className="fw-bold font-monospace">{location.latitude.toFixed(6)}</span>
                    </div>
                    <div className="d-flex justify-content-between mb-2">
                      <span className="text-muted">Longitude</span>
                      <span className="fw-bold font-monospace">{location.longitude.toFixed(6)}</span>
                    </div>
                    <div className="d-flex justify-content-between">
                      <span className="text-muted">Accuracy</span>
                      <span className="fw-bold">{Math.round(location.accuracy)} meters</span>
                    </div>
                  </div>
                  <div className="alert alert-success">
                    <i className="fas fa-check-circle me-2"></i>Location acquired successfully
                  </div>
                </div>
              ) : (
                <div className="text-center py-4">
                  <Spinner animation="border" variant="primary" className="mb-3" />
                  <p className="text-muted">Acquiring GPS location...</p>
                </div>
              )}
            </Card.Body>
          </Card>
        </Col>

        <Col md={6}>
          <Card>
            <Card.Header className="fw-bold">
              <i className="fas fa-clock me-2 text-primary"></i>Today's Status
            </Card.Header>
            <Card.Body>
              {todayStatus && todayStatus.length > 0 ? (
                <div>
                  {todayStatus.map((record, idx) => (
                    <div key={idx} className="d-flex justify-content-between align-items-center mb-2 p-2 border rounded">
                      <div>
                        <div className="fw-bold">
                          {record.check_type === 'check_in' ? (
                            <><i className="fas fa-sign-in-alt text-success me-2"></i>Check In</>
                          ) : (
                            <><i className="fas fa-sign-out-alt text-danger me-2"></i>Check Out</>
                          )}
                        </div>
                        <small className="text-muted">{new Date(record.timestamp).toLocaleTimeString()}</small>
                      </div>
                      <span className={`badge bg-${record.status === 'in_office' ? 'success' : record.status === 'out_of_office' ? 'warning' : 'danger'}`}>
                        {record.status_display}
                      </span>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-4 text-muted">
                  <i className="fas fa-calendar-day fs-2 mb-2"></i>
                  <p>No attendance records for today</p>
                </div>
              )}
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <Row className="g-3 mt-2">
        <Col md={12}>
          <Card>
            <Card.Body className="text-center py-4">
              <div className="d-flex justify-content-center gap-3">
                <Button
                  variant="success"
                  size="lg"
                  onClick={handleCheckIn}
                  disabled={!location || checkingIn || hasCheckedIn}
                  className="px-5"
                >
                  {checkingIn ? (
                    <><Spinner animation="border" size="sm" className="me-2" />Checking In...</>
                  ) : (
                    <><i className="fas fa-sign-in-alt me-2"></i>Check In</>
                  )}
                </Button>

                <Button
                  variant="danger"
                  size="lg"
                  onClick={handleCheckOut}
                  disabled={!location || checkingOut || !hasCheckedIn || hasCheckedOut}
                  className="px-5"
                >
                  {checkingOut ? (
                    <><Spinner animation="border" size="sm" className="me-2" />Checking Out...</>
                  ) : (
                    <><i className="fas fa-sign-out-alt me-2"></i>Check Out</>
                  )}
                </Button>
              </div>

              {hasCheckedIn && !hasCheckedOut && (
                <Alert variant="info" className="mt-3 mb-0">
                  <i className="fas fa-info-circle me-2"></i>You are currently checked in. Remember to check out at the end of your workday.
                </Alert>
              )}

              {hasCheckedOut && (
                <Alert variant="success" className="mt-3 mb-0">
                  <i className="fas fa-check-circle me-2"></i>You have completed your attendance for today. Have a great evening!
                </Alert>
              )}
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default CheckIn;
