"""
NGORA Attendance & Geo-fencing Module
Supports 28 offices with GPS-based check-in
"""
from django.db import models
from django.contrib.gis.db import models as gis_models
from django.contrib.gis.geos import Point
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth import get_user_model
import uuid

User = get_user_model()


class Office(models.Model):
    """Physical office locations with geo-fencing"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=20, unique=True)
    address = models.TextField()
    district = models.CharField(max_length=100)
    region = models.CharField(max_length=100)

    # Geo-fencing
    location = gis_models.PointField(geography=True, help_text="Office GPS coordinates")
    radius = models.IntegerField(
        default=200,
        validators=[MinValueValidator(50), MaxValueValidator(1000)],
        help_text="Geo-fence radius in meters"
    )

    # Office details
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    is_active = models.BooleanField(default=True)
    operating_hours_start = models.TimeField(default="08:00")
    operating_hours_end = models.TimeField(default="17:00")
    timezone = models.CharField(max_length=50, default='Africa/Kigali')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'offices'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"

    @property
    def latitude(self):
        return self.location.y if self.location else None

    @property
    def longitude(self):
        return self.location.x if self.location else None


class EmployeeOfficeAssignment(models.Model):
    """Employee to office assignments"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    employee = models.ForeignKey('hr.Employee', on_delete=models.CASCADE, related_name='office_assignments')
    office = models.ForeignKey(Office, on_delete=models.CASCADE, related_name='employee_assignments')
    is_primary = models.BooleanField(default=False)
    assigned_from = models.DateField(auto_now_add=True)
    assigned_until = models.DateField(null=True, blank=True)
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    class Meta:
        db_table = 'employee_office_assignments'
        unique_together = ['employee', 'office']
        ordering = ['-is_primary', '-assigned_from']


class AttendanceLog(models.Model):
    """Daily attendance records with GPS validation"""
    STATUS_CHOICES = [
        ('in_office', 'In Office'),
        ('out_of_office', 'Out of Office'),
        ('remote', 'Remote'),
        ('absent', 'Absent'),
        ('on_leave', 'On Leave'),
        ('weekend', 'Weekend'),
        ('holiday', 'Holiday'),
    ]

    CHECK_TYPE = [
        ('check_in', 'Check In'),
        ('check_out', 'Check Out'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    employee = models.ForeignKey('hr.Employee', on_delete=models.CASCADE, related_name='attendance_logs')

    # Check-in data
    check_type = models.CharField(max_length=20, choices=CHECK_TYPE)
    timestamp = models.DateTimeField(auto_now_add=True)
    date = models.DateField(auto_now_add=True)

    # GPS Data
    latitude = models.DecimalField(max_digits=10, decimal_places=8)
    longitude = models.DecimalField(max_digits=11, decimal_places=8)
    location = gis_models.PointField(geography=True, null=True, blank=True)
    accuracy = models.FloatField(help_text="GPS accuracy in meters", null=True, blank=True)
    altitude = models.FloatField(null=True, blank=True)

    # Office validation
    detected_office = models.ForeignKey(Office, on_delete=models.SET_NULL, null=True, blank=True, related_name='detected_attendances')
    assigned_office = models.ForeignKey(Office, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_attendances')
    distance_from_office = models.FloatField(help_text="Distance in meters", null=True, blank=True)

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='absent')
    is_valid = models.BooleanField(default=False, help_text="Within geo-fence")

    # Device info
    device_id = models.CharField(max_length=255, blank=True, help_text="Device fingerprint")
    device_type = models.CharField(max_length=50, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    # Late/Early detection
    scheduled_time = models.TimeField(null=True, blank=True)
    time_difference_minutes = models.IntegerField(null=True, blank=True, help_text="+late, -early")

    # Approval (for remote/out of office)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_attendances')
    approval_notes = models.TextField(blank=True)

    # Photo evidence (optional)
    photo = models.ImageField(upload_to='attendance_photos/%Y/%m/%d/', blank=True, null=True)

    # Notes
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'attendance_logs'
        ordering = ['-timestamp']
        unique_together = ['employee', 'date', 'check_type']

    def __str__(self):
        return f"{self.employee.get_full_name()} - {self.check_type} - {self.status}"

    def save(self, *args, **kwargs):
        if self.latitude and self.longitude:
            self.location = Point(float(self.longitude), float(self.latitude))
        super().save(*args, **kwargs)


class AttendanceSummary(models.Model):
    """Daily/Monthly attendance summaries"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    employee = models.ForeignKey('hr.Employee', on_delete=models.CASCADE, related_name='attendance_summaries')
    date = models.DateField()

    # Daily stats
    check_in_time = models.TimeField(null=True, blank=True)
    check_out_time = models.TimeField(null=True, blank=True)
    hours_worked = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    # Status counts
    is_present = models.BooleanField(default=False)
    is_late = models.BooleanField(default=False)
    late_minutes = models.IntegerField(default=0)
    is_early_departure = models.BooleanField(default=False)

    # Location
    primary_status = models.CharField(max_length=20, choices=AttendanceLog.STATUS_CHOICES, default='absent')
    office_visits = models.IntegerField(default=0)

    # Leave
    leave_type = models.CharField(max_length=50, blank=True)

    class Meta:
        db_table = 'attendance_summaries'
        unique_together = ['employee', 'date']
        ordering = ['-date']


class LeaveRequest(models.Model):
    """Leave management"""
    LEAVE_TYPES = [
        ('annual', 'Annual Leave'),
        ('sick', 'Sick Leave'),
        ('maternity', 'Maternity Leave'),
        ('paternity', 'Paternity Leave'),
        ('compassionate', 'Compassionate Leave'),
        ('study', 'Study Leave'),
        ('unpaid', 'Unpaid Leave'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('supervisor_approved', 'Supervisor Approved'),
        ('hr_approved', 'HR Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    employee = models.ForeignKey('hr.Employee', on_delete=models.CASCADE, related_name='leave_requests')
    leave_type = models.CharField(max_length=20, choices=LEAVE_TYPES)
    start_date = models.DateField()
    end_date = models.DateField()
    days_requested = models.IntegerField()
    reason = models.TextField()

    # Attachments
    supporting_document = models.FileField(upload_to='leave_docs/%Y/%m/', blank=True, null=True)

    # Approval workflow
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending')
    supervisor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='leave_supervisor_approvals')
    supervisor_approved_at = models.DateTimeField(null=True, blank=True)
    supervisor_notes = models.TextField(blank=True)

    hr_manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='leave_hr_approvals')
    hr_approved_at = models.DateTimeField(null=True, blank=True)
    hr_notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'leave_requests'
        ordering = ['-created_at']
