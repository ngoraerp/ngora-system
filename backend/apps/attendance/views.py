"""
NGORA Attendance Views - Geo-fenced check-in/out
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q, Count, Avg
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from datetime import datetime, date, timedelta

from .models import Office, EmployeeOfficeAssignment, AttendanceLog, AttendanceSummary, LeaveRequest
from .serializers import (
    OfficeSerializer, OfficeListSerializer, EmployeeOfficeAssignmentSerializer,
    AttendanceLogSerializer, CheckInSerializer, AttendanceSummarySerializer,
    LeaveRequestSerializer, LeaveApprovalSerializer
)
from .utils import determine_attendance_status, check_late_arrival, check_early_departure
from apps.authentication.permissions import IsAdmin, IsHRManager, IsSupervisor
from apps.hr.models import Employee


class OfficeViewSet(viewsets.ModelViewSet):
    """Office management with GPS coordinates"""
    queryset = Office.objects.filter(is_active=True)
    serializer_class = OfficeSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['district', 'region', 'is_active']
    search_fields = ['name', 'code', 'address']
    ordering_fields = ['name', 'created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdmin() | IsHRManager()]
        return super().get_permissions()

    def get_serializer_class(self):
        if self.action == 'list':
            return OfficeListSerializer
        return OfficeSerializer

    @action(detail=False, methods=['get'])
    def nearby(self, request):
        """Find offices near given coordinates"""
        lat = request.query_params.get('lat')
        lon = request.query_params.get('lon')
        radius = request.query_params.get('radius', 5000)  # 5km default

        if not lat or not lon:
            return Response({'error': 'lat and lon required'}, status=status.HTTP_400_BAD_REQUEST)

        from django.contrib.gis.geos import Point
        from django.contrib.gis.db.models.functions import Distance

        user_location = Point(float(lon), float(lat), srid=4326)
        offices = Office.objects.filter(
            is_active=True,
            location__distance_lte=(user_location, float(radius))
        ).annotate(
            distance=Distance('location', user_location)
        ).order_by('distance')

        serializer = OfficeListSerializer(offices, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def employees(self, request, pk=None):
        """Get employees assigned to this office"""
        office = self.get_object()
        assignments = EmployeeOfficeAssignment.objects.filter(
            office=office,
            assigned_until__isnull=True
        ).select_related('employee')

        from apps.hr.serializers import EmployeeListSerializer
        employees = [a.employee for a in assignments]
        serializer = EmployeeListSerializer(employees, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Office attendance statistics"""
        today = date.today()
        stats = []

        for office in Office.objects.filter(is_active=True):
            attendance_today = AttendanceLog.objects.filter(
                detected_office=office,
                date=today,
                check_type='check_in'
            ).count()

            assigned_count = EmployeeOfficeAssignment.objects.filter(
                office=office,
                is_primary=True,
                assigned_until__isnull=True
            ).count()

            stats.append({
                'office_id': str(office.id),
                'office_name': office.name,
                'assigned_employees': assigned_count,
                'checked_in_today': attendance_today,
                'attendance_rate': round(attendance_today / assigned_count * 100, 1) if assigned_count else 0
            })

        return Response(stats)


class EmployeeOfficeAssignmentViewSet(viewsets.ModelViewSet):
    """Manage employee office assignments"""
    queryset = EmployeeOfficeAssignment.objects.all()
    serializer_class = EmployeeOfficeAssignmentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['employee', 'office', 'is_primary']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsHRManager() | IsAdmin()]
        return super().get_permissions()

    def perform_create(self, serializer):
        # If setting as primary, unset other primary assignments
        if serializer.validated_data.get('is_primary'):
            EmployeeOfficeAssignment.objects.filter(
                employee=serializer.validated_data['employee'],
                is_primary=True
            ).update(is_primary=False)

        serializer.save(assigned_by=self.request.user)


class AttendanceLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Attendance log - read only for most users"""
    queryset = AttendanceLog.objects.all()
    serializer_class = AttendanceLogSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['employee', 'status', 'check_type', 'date', 'is_valid']
    search_fields = ['employee__first_name', 'employee__last_name', 'employee__employee_number']
    ordering_fields = ['timestamp', 'date']

    def get_queryset(self):
        user = self.request.user

        if user.is_ceo() or user.is_staff:
            return AttendanceLog.objects.all()
        elif user.is_director():
            return AttendanceLog.objects.filter(employee__department__director=user)
        elif user.is_supervisor():
            return AttendanceLog.objects.filter(employee__supervisor=user)
        elif hasattr(user, 'employee_profile'):
            return AttendanceLog.objects.filter(employee=user.employee_profile)

        return AttendanceLog.objects.none()

    @action(detail=False, methods=['post'])
    def check_in(self, request):
        """Employee check-in with GPS validation"""
        serializer = CheckInSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Get employee profile
        try:
            employee = request.user.employee_profile
        except Employee.DoesNotExist:
            return Response({'error': 'Employee profile not found'}, status=status.HTTP_404_NOT_FOUND)

        # Check if already checked in today
        today = date.today()
        existing = AttendanceLog.objects.filter(employee=employee, date=today, check_type='check_in').first()
        if existing:
            return Response({
                'error': 'Already checked in today',
                'existing': AttendanceLogSerializer(existing, context={'request': request}).data
            }, status=status.HTTP_400_BAD_REQUEST)

        # Validate location
        lat = float(serializer.validated_data['latitude'])
        lon = float(serializer.validated_data['longitude'])

        result = determine_attendance_status(employee, lat, lon, 'check_in')

        # Check late arrival
        office = result['assigned_office']
        is_late, late_minutes = False, 0
        if office:
            is_late, late_minutes = check_late_arrival(
                timezone.now().time(), 
                office.operating_hours_start
            )

        # Create attendance log
        attendance = AttendanceLog.objects.create(
            employee=employee,
            check_type='check_in',
            latitude=lat,
            longitude=lon,
            accuracy=serializer.validated_data.get('accuracy'),
            altitude=serializer.validated_data.get('altitude'),
            location=f'POINT({lon} {lat})',
            detected_office=result['detected_office'],
            assigned_office=result['assigned_office'],
            distance_from_office=result['distance_from_office'],
            status=result['status'],
            is_valid=result['is_valid'],
            device_id=serializer.validated_data.get('device_id', ''),
            device_type=serializer.validated_data.get('device_type', ''),
            ip_address=request.META.get('REMOTE_ADDR'),
            time_difference_minutes=late_minutes if is_late else 0,
            photo=serializer.validated_data.get('photo'),
            notes=serializer.validated_data.get('notes', '')
        )

        # Update or create daily summary
        summary, _ = AttendanceSummary.objects.update_or_create(
            employee=employee,
            date=today,
            defaults={
                'check_in_time': attendance.timestamp.time(),
                'is_present': True,
                'is_late': is_late,
                'late_minutes': late_minutes,
                'primary_status': attendance.status,
                'office_visits': 1 if result['is_inside'] else 0
            }
        )

        return Response({
            'message': 'Check-in successful',
            'attendance': AttendanceLogSerializer(attendance, context={'request': request}).data,
            'status': result['status'],
            'is_valid': result['is_valid'],
            'distance': result['distance_from_office'],
            'is_late': is_late,
            'late_minutes': late_minutes
        })

    @action(detail=False, methods=['post'])
    def check_out(self, request):
        """Employee check-out with GPS validation"""
        serializer = CheckInSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            employee = request.user.employee_profile
        except Employee.DoesNotExist:
            return Response({'error': 'Employee profile not found'}, status=status.HTTP_404_NOT_FOUND)

        today = date.today()

        # Check if checked in
        check_in = AttendanceLog.objects.filter(employee=employee, date=today, check_type='check_in').first()
        if not check_in:
            return Response({'error': 'No check-in found for today'}, status=status.HTTP_400_BAD_REQUEST)

        # Check if already checked out
        existing = AttendanceLog.objects.filter(employee=employee, date=today, check_type='check_out').first()
        if existing:
            return Response({'error': 'Already checked out today'}, status=status.HTTP_400_BAD_REQUEST)

        lat = float(serializer.validated_data['latitude'])
        lon = float(serializer.validated_data['longitude'])

        result = determine_attendance_status(employee, lat, lon, 'check_out')

        # Check early departure
        office = result['assigned_office']
        is_early, early_minutes = False, 0
        if office:
            is_early, early_minutes = check_early_departure(
                timezone.now().time(),
                office.operating_hours_end
            )

        attendance = AttendanceLog.objects.create(
            employee=employee,
            check_type='check_out',
            latitude=lat,
            longitude=lon,
            accuracy=serializer.validated_data.get('accuracy'),
            altitude=serializer.validated_data.get('altitude'),
            location=f'POINT({lon} {lat})',
            detected_office=result['detected_office'],
            assigned_office=result['assigned_office'],
            distance_from_office=result['distance_from_office'],
            status=result['status'],
            is_valid=result['is_valid'],
            device_id=serializer.validated_data.get('device_id', ''),
            device_type=serializer.validated_data.get('device_type', ''),
            ip_address=request.META.get('REMOTE_ADDR'),
            time_difference_minutes=early_minutes if is_early else 0,
            notes=serializer.validated_data.get('notes', '')
        )

        # Calculate hours worked
        check_in_time = datetime.combine(today, check_in.timestamp.time())
        check_out_time = datetime.combine(today, attendance.timestamp.time())
        hours_worked = round((check_out_time - check_in_time).total_seconds() / 3600, 2)

        # Update summary
        summary, _ = AttendanceSummary.objects.update_or_create(
            employee=employee,
            date=today,
            defaults={
                'check_out_time': attendance.timestamp.time(),
                'hours_worked': hours_worked,
                'is_early_departure': is_early,
                'office_visits': 1 + (1 if result['is_inside'] else 0)
            }
        )

        return Response({
            'message': 'Check-out successful',
            'attendance': AttendanceLogSerializer(attendance, context={'request': request}).data,
            'hours_worked': hours_worked,
            'is_early_departure': is_early,
            'early_minutes': early_minutes
        })

    @action(detail=False, methods=['get'])
    def my_attendance(self, request):
        """Get current user's attendance history"""
        try:
            employee = request.user.employee_profile
        except Employee.DoesNotExist:
            return Response({'error': 'Employee profile not found'}, status=status.HTTP_404_NOT_FOUND)

        start_date = request.query_params.get('start_date', (date.today() - timedelta(days=30)).isoformat())
        end_date = request.query_params.get('end_date', date.today().isoformat())

        logs = AttendanceLog.objects.filter(
            employee=employee,
            date__range=[start_date, end_date]
        ).order_by('-date', 'check_type')

        serializer = AttendanceLogSerializer(logs, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def team_attendance(self, request):
        """Supervisor: get team attendance"""
        if not (request.user.is_supervisor() or request.user.is_director() or request.user.is_ceo()):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

        date_param = request.query_params.get('date', date.today().isoformat())

        if request.user.is_supervisor():
            employees = Employee.objects.filter(supervisor=request.user)
        elif request.user.is_director():
            employees = Employee.objects.filter(department__director=request.user)
        else:
            employees = Employee.objects.all()

        attendance_data = []
        for emp in employees:
            check_in = AttendanceLog.objects.filter(employee=emp, date=date_param, check_type='check_in').first()
            check_out = AttendanceLog.objects.filter(employee=emp, date=date_param, check_type='check_out').first()

            attendance_data.append({
                'employee_id': str(emp.id),
                'employee_name': emp.get_full_name(),
                'employee_number': emp.employee_number,
                'department': emp.department.name if emp.department else None,
                'check_in': AttendanceLogSerializer(check_in, context={'request': request}).data if check_in else None,
                'check_out': AttendanceLogSerializer(check_out, context={'request': request}).data if check_out else None,
                'status': check_in.status if check_in else 'absent',
                'hours_worked': AttendanceSummary.objects.filter(employee=emp, date=date_param).first().hours_worked if AttendanceSummary.objects.filter(employee=emp, date=date_param).exists() else 0
            })

        return Response(attendance_data)


class AttendanceSummaryViewSet(viewsets.ReadOnlyModelViewSet):
    """Attendance summaries"""
    queryset = AttendanceSummary.objects.all()
    serializer_class = AttendanceSummarySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['employee', 'date', 'is_present', 'is_late']
    ordering_fields = ['date', 'hours_worked']

    def get_queryset(self):
        user = self.request.user
        if user.is_ceo() or user.is_staff:
            return AttendanceSummary.objects.all()
        elif user.is_director():
            return AttendanceSummary.objects.filter(employee__department__director=user)
        elif user.is_supervisor():
            return AttendanceSummary.objects.filter(employee__supervisor=user)
        elif hasattr(user, 'employee_profile'):
            return AttendanceSummary.objects.filter(employee=user.employee_profile)
        return AttendanceSummary.objects.none()

    @action(detail=False, methods=['get'])
    def monthly_report(self, request):
        """Monthly attendance statistics"""
        year = int(request.query_params.get('year', date.today().year))
        month = int(request.query_params.get('month', date.today().month))

        from django.db.models import Count, Sum, Avg, Q

        summaries = AttendanceSummary.objects.filter(
            date__year=year,
            date__month=month
        )

        if request.user.is_supervisor():
            summaries = summaries.filter(employee__supervisor=request.user)
        elif hasattr(request.user, 'employee_profile'):
            summaries = summaries.filter(employee=request.user.employee_profile)

        stats = summaries.aggregate(
            total_days=Count('id'),
            present_days=Count('id', filter=Q(is_present=True)),
            late_days=Count('id', filter=Q(is_late=True)),
            early_departures=Count('id', filter=Q(is_early_departure=True)),
            total_hours=Sum('hours_worked'),
            avg_hours=Avg('hours_worked')
        )

        # Per-employee breakdown
        employee_stats = summaries.values('employee__first_name', 'employee__last_name').annotate(
            days_present=Count('id', filter=Q(is_present=True)),
            days_late=Count('id', filter=Q(is_late=True)),
            total_hours=Sum('hours_worked')
        ).order_by('-days_present')

        return Response({
            'period': f"{year}-{month:02d}",
            'summary': stats,
            'employee_breakdown': list(employee_stats)
        })


class LeaveRequestViewSet(viewsets.ModelViewSet):
    """Leave request management"""
    queryset = LeaveRequest.objects.all()
    serializer_class = LeaveRequestSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['employee', 'leave_type', 'status', 'start_date']
    ordering_fields = ['created_at', 'start_date']

    def get_queryset(self):
        user = self.request.user
        if user.is_ceo() or user.is_staff or user.is_hr_manager():
            return LeaveRequest.objects.all()
        elif user.is_director():
            return LeaveRequest.objects.filter(employee__department__director=user)
        elif user.is_supervisor():
            return LeaveRequest.objects.filter(employee__supervisor=user)
        elif hasattr(user, 'employee_profile'):
            return LeaveRequest.objects.filter(employee=user.employee_profile)
        return LeaveRequest.objects.none()

    def perform_create(self, serializer):
        employee = self.request.user.employee_profile
        serializer.save(employee=employee)

    @action(detail=True, methods=['post'])
    def supervisor_approve(self, request, pk=None):
        """Supervisor approves leave"""
        leave = self.get_object()

        if not (request.user.is_supervisor() and leave.employee.supervisor == request.user):
            return Response({'error': 'Not authorized to approve this leave'}, status=status.HTTP_403_FORBIDDEN)

        serializer = LeaveApprovalSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        action = serializer.validated_data['action']

        if action == 'approve':
            leave.status = 'supervisor_approved'
            leave.supervisor = request.user
            leave.supervisor_approved_at = timezone.now()
        else:
            leave.status = 'rejected'
            leave.supervisor = request.user
            leave.supervisor_notes = serializer.validated_data.get('notes', '')

        leave.save()
        return Response(LeaveRequestSerializer(leave, context={'request': request}).data)

    @action(detail=True, methods=['post'])
    def hr_approve(self, request, pk=None):
        """HR Manager final approval"""
        leave = self.get_object()

        if not request.user.is_hr_manager():
            return Response({'error': 'HR Manager approval required'}, status=status.HTTP_403_FORBIDDEN)

        if leave.status != 'supervisor_approved':
            return Response({'error': 'Supervisor approval required first'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = LeaveApprovalSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        action = serializer.validated_data['action']

        if action == 'approve':
            leave.status = 'hr_approved'
            leave.hr_manager = request.user
            leave.hr_approved_at = timezone.now()
            leave.hr_notes = serializer.validated_data.get('notes', '')
        else:
            leave.status = 'rejected'
            leave.hr_manager = request.user
            leave.hr_notes = serializer.validated_data.get('notes', '')

        leave.save()
        return Response(LeaveRequestSerializer(leave, context={'request': request}).data)
