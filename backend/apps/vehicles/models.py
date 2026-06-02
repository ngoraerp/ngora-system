"""
NGORA Vehicle & Driver Management Module
Auto-assignment logic for activities
"""
from django.db import models
from django.contrib.auth import get_user_model
import uuid

User = get_user_model()


class Vehicle(models.Model):
    """Vehicle fleet management"""
    VEHICLE_CATEGORIES = [
        ('pool', 'Pool Vehicle'),
        ('executive', 'Executive Vehicle'),
        ('field', 'Field Vehicle'),
        ('emergency', 'Emergency Vehicle'),
    ]

    FUEL_TYPES = [
        ('petrol', 'Petrol'),
        ('diesel', 'Diesel'),
        ('electric', 'Electric'),
        ('hybrid', 'Hybrid'),
    ]

    STATUS_CHOICES = [
        ('available', 'Available'),
        ('in_use', 'In Use'),
        ('maintenance', 'Under Maintenance'),
        ('reserved', 'Reserved'),
        ('out_of_service', 'Out of Service'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    registration_number = models.CharField(max_length=50, unique=True)
    make = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    year = models.IntegerField()
    color = models.CharField(max_length=50, blank=True)

    vehicle_type = models.CharField(max_length=50, choices=[
        ('sedan', 'Sedan'),
        ('suv', 'SUV'),
        ('pickup', 'Pickup'),
        ('truck', 'Truck'),
        ('van', 'Van'),
        ('motorcycle', 'Motorcycle'),
        ('other', 'Other'),
    ])
    category = models.CharField(max_length=20, choices=VEHICLE_CATEGORIES, default='pool')
    fuel_type = models.CharField(max_length=20, choices=FUEL_TYPES, default='petrol')

    # Capacity
    seating_capacity = models.IntegerField(default=5)
    cargo_capacity = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, help_text="Cargo capacity in kg")

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    current_mileage = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # Assignment
    assigned_driver = models.ForeignKey('Driver', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_vehicle')
    assigned_office = models.ForeignKey('attendance.Office', on_delete=models.SET_NULL, null=True, blank=True, related_name='vehicles')

    # Documents
    insurance_expiry = models.DateField()
    inspection_date = models.DateField()
    next_service_due = models.DateField()

    # Purchase info
    purchase_date = models.DateField(null=True, blank=True)
    purchase_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'vehicles'
        ordering = ['registration_number']

    def __str__(self):
        return f"{self.registration_number} - {self.make} {self.model}"

    @property
    def is_available(self):
        return self.status == 'available'

    @property
    def needs_maintenance(self):
        from datetime import date
        return self.next_service_due <= date.today() or self.status == 'maintenance'


class Driver(models.Model):
    """Driver management"""
    LICENSE_TYPES = [
        ('a', 'Class A - Motorcycle'),
        ('b', 'Class B - Light Vehicle'),
        ('c', 'Class C - Medium Vehicle'),
        ('d', 'Class D - Heavy Vehicle'),
        ('e', 'Class E - Articulated'),
        ('f', 'Class F - Public Transport'),
    ]

    STATUS_CHOICES = [
        ('available', 'Available'),
        ('assigned', 'Assigned'),
        ('on_leave', 'On Leave'),
        ('suspended', 'Suspended'),
        ('inactive', 'Inactive'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    employee = models.OneToOneField('hr.Employee', on_delete=models.CASCADE, related_name='driver_profile', null=True, blank=True)

    # Personal
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=20)
    email = models.EmailField(blank=True)

    # License
    license_number = models.CharField(max_length=50, unique=True)
    license_type = models.CharField(max_length=20, choices=LICENSE_TYPES)
    license_expiry = models.DateField()
    years_experience = models.IntegerField(default=0)

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')

    # Current assignment
    current_vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, blank=True, related_name='current_driver')

    # Performance
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=5.00)
    total_trips = models.IntegerField(default=0)

    # Documents
    medical_certificate_expiry = models.DateField(null=True, blank=True)
    defensive_driving_cert = models.BooleanField(default=False)

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'drivers'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.license_number})"

    @property
    def is_available(self):
        return self.status == 'available' and not self.current_vehicle

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class VehicleAssignment(models.Model):
    """Vehicle assignment to activities"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='assignments')
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE, related_name='assignments')
    activity = models.ForeignKey('activities.Activity', on_delete=models.CASCADE, related_name='vehicle_assignments')

    # Assignment details
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='vehicle_assignments_made')
    assigned_at = models.DateTimeField(auto_now_add=True)

    # Trip details
    departure_time = models.DateTimeField(null=True, blank=True)
    estimated_return = models.DateTimeField(null=True, blank=True)
    actual_return = models.DateTimeField(null=True, blank=True)

    # Status
    status = models.CharField(max_length=20, choices=[
        ('scheduled', 'Scheduled'),
        ('in_transit', 'In Transit'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], default='scheduled')

    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'vehicle_assignments'
        ordering = ['-assigned_at']


class VehicleTripLog(models.Model):
    """Detailed trip tracking"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='trip_logs')
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE, related_name='trip_logs')
    assignment = models.ForeignKey(VehicleAssignment, on_delete=models.SET_NULL, null=True, blank=True)

    # Trip details
    start_time = models.DateTimeField()
    end_time = models.DateTimeField(null=True, blank=True)
    start_mileage = models.DecimalField(max_digits=10, decimal_places=2)
    end_mileage = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    distance = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    # Route
    start_location = models.CharField(max_length=255)
    end_location = models.CharField(max_length=255)
    purpose = models.TextField()

    # Passengers
    passengers_count = models.IntegerField(default=1)
    passengers = models.JSONField(default=list, help_text="List of passenger names/IDs")

    # Fuel
    fuel_consumed = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    fuel_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    # Issues
    issues_reported = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'vehicle_trip_logs'
        ordering = ['-start_time']


class MaintenanceRecord(models.Model):
    """Vehicle maintenance history"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='maintenance_records')

    maintenance_type = models.CharField(max_length=50, choices=[
        ('routine', 'Routine Service'),
        ('repair', 'Repair'),
        ('inspection', 'Inspection'),
        ('tire_change', 'Tire Change'),
        ('oil_change', 'Oil Change'),
        ('brake_service', 'Brake Service'),
        ('other', 'Other'),
    ])

    description = models.TextField()
    service_date = models.DateField()
    completion_date = models.DateField(null=True, blank=True)

    # Costs
    parts_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    labor_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # Service provider
    service_provider = models.CharField(max_length=255, blank=True)
    service_provider_contact = models.CharField(max_length=100, blank=True)

    # Mileage at service
    mileage_at_service = models.DecimalField(max_digits=10, decimal_places=2)

    # Next service
    next_service_mileage = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    next_service_date = models.DateField(null=True, blank=True)

    # Status
    status = models.CharField(max_length=20, choices=[
        ('scheduled', 'Scheduled'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], default='scheduled')

    performed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'maintenance_records'
        ordering = ['-service_date']

    def save(self, *args, **kwargs):
        self.total_cost = self.parts_cost + self.labor_cost
        super().save(*args, **kwargs)
