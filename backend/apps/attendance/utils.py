"""
NGORA Attendance Utilities - Geo-fencing and GPS validation
"""
from django.contrib.gis.geos import Point
from django.contrib.gis.db.models.functions import Distance
from django.conf import settings
from geopy.distance import geodesic
import math


def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two GPS coordinates in meters"""
    try:
        return geodesic((lat1, lon1), (lat2, lon2)).meters
    except Exception:
        # Fallback to Haversine formula
        R = 6371000  # Earth radius in meters
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)

        a = math.sin(delta_phi/2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        return R * c


def validate_geo_fence(employee_latitude, employee_longitude, office):
    """
    Check if employee is within office geo-fence
    Returns: (is_inside, distance_meters, status)
    """
    if not office or not office.location:
        return False, None, 'unknown'

    office_lat = office.location.y
    office_lon = office.location.x

    distance = calculate_distance(
        float(employee_latitude), 
        float(employee_longitude),
        float(office_lat), 
        float(office_lon)
    )

    is_inside = distance <= office.radius

    if is_inside:
        status = 'in_office'
    else:
        # Check if inside another office
        from .models import Office
        other_offices = Office.objects.filter(is_active=True).exclude(id=office.id)
        for other in other_offices:
            other_dist = calculate_distance(
                float(employee_latitude), float(employee_longitude),
                float(other.location.y), float(other.location.x)
            )
            if other_dist <= other.radius:
                return False, distance, 'out_of_office'

        status = 'remote'

    return is_inside, distance, status


def determine_attendance_status(employee, latitude, longitude, check_type='check_in'):
    """
    Determine attendance status based on GPS and office assignment
    Returns dict with status, office, distance, is_valid
    """
    from .models import EmployeeOfficeAssignment, Office

    # Get primary assigned office
    primary_assignment = EmployeeOfficeAssignment.objects.filter(
        employee=employee, 
        is_primary=True,
        assigned_until__isnull=True
    ).select_related('office').first()

    assigned_office = primary_assignment.office if primary_assignment else None

    if assigned_office:
        is_inside, distance, status = validate_geo_fence(
            latitude, longitude, assigned_office
        )
    else:
        # Check all offices
        is_inside = False
        distance = None
        status = 'remote'

        for office in Office.objects.filter(is_active=True):
            inside, dist, _ = validate_geo_fence(latitude, longitude, office)
            if inside:
                is_inside = True
                distance = dist
                status = 'in_office'
                assigned_office = office
                break

    # Determine if valid (must be in assigned office or approved remote)
    is_valid = is_inside if assigned_office else False

    return {
        'status': status,
        'assigned_office': assigned_office,
        'detected_office': assigned_office if is_inside else None,
        'distance_from_office': round(distance, 2) if distance else None,
        'is_valid': is_valid,
        'is_inside': is_inside
    }


def check_late_arrival(check_in_time, office_start_time):
    """Check if employee is late and by how many minutes"""
    from datetime import datetime, time

    if not office_start_time:
        return False, 0

    if isinstance(check_in_time, datetime):
        check_in_time = check_in_time.time()

    if isinstance(office_start_time, str):
        hour, minute = map(int, office_start_time.split(':'))
        office_start_time = time(hour, minute)

    check_in_minutes = check_in_time.hour * 60 + check_in_time.minute
    start_minutes = office_start_time.hour * 60 + office_start_time.minute

    diff = check_in_minutes - start_minutes

    return diff > 0, max(0, diff)


def check_early_departure(check_out_time, office_end_time):
    """Check if employee left early"""
    from datetime import datetime, time

    if not office_end_time:
        return False, 0

    if isinstance(check_out_time, datetime):
        check_out_time = check_out_time.time()

    if isinstance(office_end_time, str):
        hour, minute = map(int, office_end_time.split(':'))
        office_end_time = time(hour, minute)

    check_out_minutes = check_out_time.hour * 60 + check_out_time.minute
    end_minutes = office_end_time.hour * 60 + office_end_time.minute

    diff = end_minutes - check_out_minutes

    return diff > 0, max(0, diff)
