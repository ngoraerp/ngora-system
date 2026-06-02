"""
NGORA Attendance Serializers
"""
from rest_framework import serializers
from rest_framework_gis.serializers import GeoFeatureModelSerializer
from .models import Office, EmployeeOfficeAssignment, AttendanceLog, AttendanceSummary, LeaveRequest


class OfficeSerializer(GeoFeatureModelSerializer):
    latitude = serializers.FloatField(source='location.y', read_only=True)
    longitude = serializers.FloatField(source='location.x', read_only=True)
    employee_count = serializers.IntegerField(source='employee_assignments.count', read_only=True)

    class Meta:
        model = Office
        geo_field = 'location'
        fields = ['id', 'name', 'code', 'address', 'district', 'region',
                  'latitude', 'longitude', 'radius', 'contact_phone', 'contact_email',
                  'is_active', 'operating_hours_start', 'operating_hours_end',
                  'employee_count', 'created_at']
        read_only_fields = ['id', 'created_at']


class OfficeListSerializer(serializers.ModelSerializer):
    latitude = serializers.FloatField(source='location.y', read_only=True)
    longitude = serializers.FloatField(source='location.x', read_only=True)

    class Meta:
        model = Office
        fields = ['id', 'name', 'code', 'latitude', 'longitude', 'radius', 'is_active']


class EmployeeOfficeAssignmentSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.get_full_name', read_only=True)
    office_name = serializers.CharField(source='office.name', read_only=True)
    assigned_by_name = serializers.CharField(source='assigned_by.get_full_name', read_only=True)

    class Meta:
        model = EmployeeOfficeAssignment
        fields = ['id', 'employee', 'employee_name', 'office', 'office_name',
                  'is_primary', 'assigned_from', 'assigned_until', 'assigned_by', 'assigned_by_name']
        read_only_fields = ['id', 'assigned_from']


class AttendanceLogSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.get_full_name', read_only=True)
    employee_number = serializers.CharField(source='employee.employee_number', read_only=True)
    office_name = serializers.CharField(source='detected_office.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    check_type_display = serializers.CharField(source='get_check_type_display', read_only=True)
    photo_url = serializers.SerializerMethodField()

    class Meta:
        model = AttendanceLog
        fields = ['id', 'employee', 'employee_name', 'employee_number', 'check_type',
                  'check_type_display', 'timestamp', 'date', 'latitude', 'longitude',
                  'accuracy', 'detected_office', 'office_name', 'assigned_office',
                  'distance_from_office', 'status', 'status_display', 'is_valid',
                  'device_type', 'time_difference_minutes', 'approved_by',
                  'approval_notes', 'photo_url', 'notes']
        read_only_fields = ['id', 'timestamp', 'date', 'status', 'is_valid', 'distance_from_office']

    def get_photo_url(self, obj):
        request = self.context.get('request')
        if obj.photo and request:
            return request.build_absolute_uri(obj.photo.url)
        return None


class CheckInSerializer(serializers.Serializer):
    """Check-in request with GPS coordinates"""
    latitude = serializers.DecimalField(max_digits=10, decimal_places=8)
    longitude = serializers.DecimalField(max_digits=11, decimal_places=8)
    accuracy = serializers.FloatField(required=False, allow_null=True)
    altitude = serializers.FloatField(required=False, allow_null=True)
    device_id = serializers.CharField(max_length=255, required=False, allow_blank=True)
    device_type = serializers.CharField(max_length=50, required=False, allow_blank=True)
    notes = serializers.CharField(required=False, allow_blank=True)
    photo = serializers.ImageField(required=False, allow_null=True)

    def validate_latitude(self, value):
        if not -90 <= float(value) <= 90:
            raise serializers.ValidationError("Invalid latitude")
        return value

    def validate_longitude(self, value):
        if not -180 <= float(value) <= 180:
            raise serializers.ValidationError("Invalid longitude")
        return value


class AttendanceSummarySerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.get_full_name', read_only=True)
    employee_number = serializers.CharField(source='employee.employee_number', read_only=True)
    status_display = serializers.CharField(source='get_primary_status_display', read_only=True)

    class Meta:
        model = AttendanceSummary
        fields = ['id', 'employee', 'employee_name', 'employee_number', 'date',
                  'check_in_time', 'check_out_time', 'hours_worked', 'is_present',
                  'is_late', 'late_minutes', 'is_early_departure', 'primary_status',
                  'status_display', 'office_visits', 'leave_type']


class LeaveRequestSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.get_full_name', read_only=True)
    leave_type_display = serializers.CharField(source='get_leave_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    supervisor_name = serializers.CharField(source='supervisor.get_full_name', read_only=True)
    hr_manager_name = serializers.CharField(source='hr_manager.get_full_name', read_only=True)
    supporting_doc_url = serializers.SerializerMethodField()
    days_remaining = serializers.SerializerMethodField()

    class Meta:
        model = LeaveRequest
        fields = ['id', 'employee', 'employee_name', 'leave_type', 'leave_type_display',
                  'start_date', 'end_date', 'days_requested', 'reason',
                  'supporting_document', 'supporting_doc_url',
                  'status', 'status_display', 'supervisor', 'supervisor_name',
                  'supervisor_approved_at', 'supervisor_notes',
                  'hr_manager', 'hr_manager_name', 'hr_approved_at', 'hr_notes',
                  'days_remaining', 'created_at', 'updated_at']
        read_only_fields = ['id', 'status', 'supervisor', 'supervisor_approved_at',
                           'hr_manager', 'hr_approved_at', 'created_at', 'updated_at']

    def get_supporting_doc_url(self, obj):
        request = self.context.get('request')
        if obj.supporting_document and request:
            return request.build_absolute_uri(obj.supporting_document.url)
        return None

    def get_days_remaining(self, obj):
        from datetime import date
        if obj.end_date >= date.today():
            return (obj.end_date - date.today()).days
        return 0

    def validate(self, data):
        if data['start_date'] > data['end_date']:
            raise serializers.ValidationError("End date must be after start date")

        days = (data['end_date'] - data['start_date']).days + 1
        data['days_requested'] = days

        # Check overlapping leave
        overlapping = LeaveRequest.objects.filter(
            employee=data['employee'],
            start_date__lte=data['end_date'],
            end_date__gte=data['start_date'],
            status__in=['pending', 'supervisor_approved', 'hr_approved']
        ).exclude(pk=self.instance.pk if self.instance else None)

        if overlapping.exists():
            raise serializers.ValidationError("Overlapping leave request exists")

        return data


class LeaveApprovalSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=['approve', 'reject'])
    notes = serializers.CharField(required=False, allow_blank=True)
