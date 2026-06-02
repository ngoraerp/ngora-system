"""
NGORA Vehicles Serializers
"""
from rest_framework import serializers
from .models import Vehicle, Driver, VehicleAssignment, VehicleTripLog, MaintenanceRecord


class VehicleListSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    fuel_type_display = serializers.CharField(source='get_fuel_type_display', read_only=True)
    vehicle_type_display = serializers.CharField(source='get_vehicle_type_display', read_only=True)
    assigned_driver_name = serializers.CharField(source='assigned_driver.full_name', read_only=True)
    needs_maintenance = serializers.BooleanField(read_only=True)

    class Meta:
        model = Vehicle
        fields = ['id', 'registration_number', 'make', 'model', 'year', 'color',
                  'vehicle_type', 'vehicle_type_display', 'category', 'category_display',
                  'fuel_type', 'fuel_type_display', 'seating_capacity', 'status', 'status_display',
                  'current_mileage', 'assigned_driver', 'assigned_driver_name',
                  'assigned_office', 'needs_maintenance', 'next_service_due']


class VehicleDetailSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    fuel_type_display = serializers.CharField(source='get_fuel_type_display', read_only=True)
    vehicle_type_display = serializers.CharField(source='get_vehicle_type_display', read_only=True)
    assigned_driver_name = serializers.CharField(source='assigned_driver.full_name', read_only=True)
    assigned_office_name = serializers.CharField(source='assigned_office.name', read_only=True)

    class Meta:
        model = Vehicle
        fields = ['id', 'registration_number', 'make', 'model', 'year', 'color',
                  'vehicle_type', 'vehicle_type_display', 'category', 'category_display',
                  'fuel_type', 'fuel_type_display', 'seating_capacity', 'cargo_capacity',
                  'status', 'status_display', 'current_mileage',
                  'assigned_driver', 'assigned_driver_name', 'assigned_office', 'assigned_office_name',
                  'insurance_expiry', 'inspection_date', 'next_service_due',
                  'purchase_date', 'purchase_price', 'notes', 'created_at', 'updated_at']


class VehicleCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = ['registration_number', 'make', 'model', 'year', 'color',
                  'vehicle_type', 'category', 'fuel_type', 'seating_capacity', 'cargo_capacity',
                  'insurance_expiry', 'inspection_date', 'next_service_due',
                  'purchase_date', 'purchase_price', 'notes']

    def validate_registration_number(self, value):
        if Vehicle.objects.filter(registration_number__iexact=value).exists():
            raise serializers.ValidationError("Registration number already exists")
        return value.upper()


class DriverListSerializer(serializers.ModelSerializer):
    license_type_display = serializers.CharField(source='get_license_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    current_vehicle_reg = serializers.CharField(source='current_vehicle.registration_number', read_only=True)

    class Meta:
        model = Driver
        fields = ['id', 'full_name', 'first_name', 'last_name', 'phone_number', 'email',
                  'license_number', 'license_type', 'license_type_display',
                  'license_expiry', 'years_experience', 'status', 'status_display',
                  'current_vehicle', 'current_vehicle_reg', 'rating', 'total_trips']


class DriverDetailSerializer(serializers.ModelSerializer):
    license_type_display = serializers.CharField(source='get_license_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    current_vehicle_reg = serializers.CharField(source='current_vehicle.registration_number', read_only=True)

    class Meta:
        model = Driver
        fields = ['id', 'employee', 'full_name', 'first_name', 'last_name',
                  'phone_number', 'email', 'license_number', 'license_type', 'license_type_display',
                  'license_expiry', 'years_experience', 'status', 'status_display',
                  'current_vehicle', 'current_vehicle_reg', 'rating', 'total_trips',
                  'medical_certificate_expiry', 'defensive_driving_cert', 'notes',
                  'created_at', 'updated_at']


class DriverCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Driver
        fields = ['employee', 'first_name', 'last_name', 'phone_number', 'email',
                  'license_number', 'license_type', 'license_expiry', 'years_experience',
                  'medical_certificate_expiry', 'defensive_driving_cert', 'notes']

    def validate_license_number(self, value):
        if Driver.objects.filter(license_number__iexact=value).exists():
            raise serializers.ValidationError("License number already exists")
        return value.upper()


class VehicleAssignmentSerializer(serializers.ModelSerializer):
    vehicle_details = VehicleListSerializer(source='vehicle', read_only=True)
    driver_name = serializers.CharField(source='driver.full_name', read_only=True)
    activity_title = serializers.CharField(source='activity.title', read_only=True)
    assigned_by_name = serializers.CharField(source='assigned_by.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = VehicleAssignment
        fields = ['id', 'vehicle', 'vehicle_details', 'driver', 'driver_name',
                  'activity', 'activity_title', 'assigned_by', 'assigned_by_name',
                  'assigned_at', 'departure_time', 'estimated_return', 'actual_return',
                  'status', 'status_display', 'notes']


class VehicleAssignmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = VehicleAssignment
        fields = ['vehicle', 'driver', 'activity', 'departure_time', 'estimated_return', 'notes']


class VehicleTripLogSerializer(serializers.ModelSerializer):
    vehicle_reg = serializers.CharField(source='vehicle.registration_number', read_only=True)
    driver_name = serializers.CharField(source='driver.full_name', read_only=True)

    class Meta:
        model = VehicleTripLog
        fields = ['id', 'vehicle', 'vehicle_reg', 'driver', 'driver_name', 'assignment',
                  'start_time', 'end_time', 'start_mileage', 'end_mileage', 'distance',
                  'start_location', 'end_location', 'purpose', 'passengers_count',
                  'passengers', 'fuel_consumed', 'fuel_cost', 'issues_reported', 'created_at']


class VehicleTripLogCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = VehicleTripLog
        fields = ['vehicle', 'driver', 'assignment', 'start_time', 'start_mileage',
                  'start_location', 'end_location', 'purpose', 'passengers_count', 'passengers']


class MaintenanceRecordSerializer(serializers.ModelSerializer):
    vehicle_reg = serializers.CharField(source='vehicle.registration_number', read_only=True)
    maintenance_type_display = serializers.CharField(source='get_maintenance_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    performed_by_name = serializers.CharField(source='performed_by.get_full_name', read_only=True)

    class Meta:
        model = MaintenanceRecord
        fields = ['id', 'vehicle', 'vehicle_reg', 'maintenance_type', 'maintenance_type_display',
                  'description', 'service_date', 'completion_date', 'parts_cost', 'labor_cost',
                  'total_cost', 'service_provider', 'service_provider_contact',
                  'mileage_at_service', 'next_service_mileage', 'next_service_date',
                  'status', 'status_display', 'performed_by', 'performed_by_name',
                  'notes', 'created_at']


class MaintenanceRecordCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = MaintenanceRecord
        fields = ['vehicle', 'maintenance_type', 'description', 'service_date',
                  'parts_cost', 'labor_cost', 'service_provider', 'service_provider_contact',
                  'mileage_at_service', 'next_service_mileage', 'next_service_date', 'notes']


class AutoAssignmentRequestSerializer(serializers.Serializer):
    activity_id = serializers.UUIDField()
    required_capacity = serializers.IntegerField(default=1, min_value=1)
    vehicle_category = serializers.ChoiceField(choices=['pool', 'executive', 'field', 'emergency'], default='pool')
    preferred_fuel_type = serializers.ChoiceField(choices=['petrol', 'diesel', 'electric', 'hybrid'], required=False, allow_null=True)
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField()
    location = serializers.CharField(max_length=255)

    def validate(self, data):
        if data['start_time'] >= data['end_time']:
            raise serializers.ValidationError("End time must be after start time")
        return data
