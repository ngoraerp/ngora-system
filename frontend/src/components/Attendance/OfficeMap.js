import React, { useState, useEffect } from 'react';
import { Card, Badge, ListGroup, Row, Col } from 'react-bootstrap';
import { MapContainer, TileLayer, Marker, Popup, Circle } from 'react-leaflet';
import { attendanceAPI } from '../../services/attendance';
import { MAP_CONFIG } from '../../utils/constants';
import L from 'leaflet';

// Fix for default markers in react-leaflet
import icon from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';

let DefaultIcon = L.icon({
  iconUrl: icon,
  shadowUrl: iconShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41]
});

L.Marker.prototype.options.icon = DefaultIcon;

const OfficeMap = () => {
  const [offices, setOffices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedOffice, setSelectedOffice] = useState(null);

  useEffect(() => {
    fetchOffices();
  }, []);

  const fetchOffices = async () => {
    try {
      const response = await attendanceAPI.getOffices();
      setOffices(response.data.results || response.data);
    } catch (error) {
      console.error('Failed to fetch offices:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="text-center py-5">
        <div className="loading-spinner mb-3" style={{ width: 40, height: 40 }}></div>
        <p className="text-muted">Loading offices...</p>
      </div>
    );
  }

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h4 className="mb-1">Office Locations</h4>
          <p className="text-muted mb-0">Geo-fenced office locations ({offices.length} offices)</p>
        </div>
      </div>

      <Row className="g-3">
        <Col md={8}>
          <Card>
            <Card.Body className="p-0">
              <MapContainer
                center={MAP_CONFIG.defaultCenter}
                zoom={MAP_CONFIG.defaultZoom}
                style={{ height: '500px', width: '100%', borderRadius: '8px' }}
              >
                <TileLayer
                  attribution={MAP_CONFIG.attribution}
                  url={MAP_CONFIG.tileUrl}
                />
                {offices.map((office) => (
                  <React.Fragment key={office.id}>
                    <Marker
                      position={[office.latitude, office.longitude]}
                      eventHandlers={{
                        click: () => setSelectedOffice(office),
                      }}
                    >
                      <Popup>
                        <div>
                          <h6 className="fw-bold mb-1">{office.name}</h6>
                          <p className="mb-1 small">{office.address}</p>
                          <Badge bg="primary">{office.district}</Badge>
                          <div className="mt-1 small text-muted">
                            Radius: {office.radius}m
                          </div>
                        </div>
                      </Popup>
                    </Marker>
                    <Circle
                      center={[office.latitude, office.longitude]}
                      radius={office.radius}
                      pathOptions={{
                        fillColor: '#3498db',
                        fillOpacity: 0.2,
                        color: '#2980b9',
                        weight: 2,
                      }}
                    />
                  </React.Fragment>
                ))}
              </MapContainer>
            </Card.Body>
          </Card>
        </Col>

        <Col md={4}>
          <Card>
            <Card.Header className="fw-bold">
              <i className="fas fa-list me-2 text-primary"></i>Office List
            </Card.Header>
            <ListGroup variant="flush">
              {offices.map((office) => (
                <ListGroup.Item
                  key={office.id}
                  action
                  active={selectedOffice?.id === office.id}
                  onClick={() => setSelectedOffice(office)}
                >
                  <div className="d-flex justify-content-between align-items-start">
                    <div>
                      <div className="fw-bold">{office.name}</div>
                      <small className="text-muted">{office.code}</small>
                    </div>
                    <Badge bg={office.is_active ? 'success' : 'secondary'}>
                      {office.is_active ? 'Active' : 'Inactive'}
                    </Badge>
                  </div>
                  <div className="mt-1 small text-muted">
                    <i className="fas fa-map-marker-alt me-1"></i>
                    {office.district}, {office.region}
                  </div>
                  <div className="small text-muted">
                    <i className="fas fa-bullseye me-1"></i>
                    Radius: {office.radius}m
                  </div>
                </ListGroup.Item>
              ))}
            </ListGroup>
          </Card>

          {selectedOffice && (
            <Card className="mt-3">
              <Card.Header className="fw-bold">{selectedOffice.name}</Card.Header>
              <Card.Body>
                <div className="mb-2">
                  <small className="text-muted">Address</small>
                  <div>{selectedOffice.address}</div>
                </div>
                <div className="mb-2">
                  <small className="text-muted">Coordinates</small>
                  <div className="font-monospace">
                    {selectedOffice.latitude?.toFixed(6)}, {selectedOffice.longitude?.toFixed(6)}
                  </div>
                </div>
                <div className="mb-2">
                  <small className="text-muted">Operating Hours</small>
                  <div>{selectedOffice.operating_hours_start} - {selectedOffice.operating_hours_end}</div>
                </div>
                <div className="mb-2">
                  <small className="text-muted">Contact</small>
                  <div>{selectedOffice.contact_phone || 'N/A'}</div>
                </div>
                <div>
                  <small className="text-muted">Employees Assigned</small>
                  <div className="h5">{selectedOffice.employee_count || 0}</div>
                </div>
              </Card.Body>
            </Card>
          )}
        </Col>
      </Row>
    </div>
  );
};

export default OfficeMap;
