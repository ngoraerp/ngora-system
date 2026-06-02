"""
NGORA Vehicles Views with Auto-Assignment Logic
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q, Count
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from datetime import date, datetime

from .models import Vehicle, Driver, VehicleAssignment, VehicleTripLog, MaintenanceRecord
from .serializers import (
    VehicleListSerializer, VehicleDetailSerializer, VehicleCreateSerializer,
    DriverListSerializer, DriverDetailSerializer, DriverCreateSerializer,
    VehicleAssignmentSerializer, VehicleAssignmentCreateSerializer,
    VehicleTripLogSerializer, VehicleTripLogCreateSerializer,
    MaintenanceRecordSerializer, MaintenanceRecordCreateSerializer,
    AutoAssignmentRequestSerializer
)
from apps.authentication.permissions import IsAdmin, IsSupervisor, IsFinanceManager
from apps.notifications.utils import create_notification


class VehicleViewSet(viewsets.ModelViewSet):
    """Vehicle fleet management"""
    queryset = Vehicle.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'category', 'fuel_type', 'assigned_office']
    search_fields = ['registration_number', 'make', 'model']
    ordering_fields = ['registration_number', 'year', 'current_mileage']

    def get_serializer_class(self):
        if self.action == 'create':
            return VehicleCreateSerializer
        elif self.action == 'retrieve':
            return VehicleDetailSerializer
        return VehicleListSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdmin() | IsFinanceManager()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'])
    def available(self, request):
        """Get available vehicles"""
        vehicles = Vehicle.objects.filter(status='available')
        serializer = VehicleListSerializer(vehicles, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def needing_maintenance(self, request):
        """Get vehicles needing maintenance"""
        vehicles = Vehicle.objects.filter(
            Q(next_service_due__lte=date.today()) |
            Q(status='maintenance') |
            Q(insurance_expiry__lte=date.today())
        )
        serializer = VehicleListSerializer(vehicles, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def auto_assign(self, request):
        """Auto-assign vehicle and driver to activity"""
        serializer = AutoAssignmentRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        activity_id = data['activity_id']
        required_capacity = data['required_capacity']
        vehicle_category = data['vehicle_category']
        preferred_fuel = data.get('preferred_fuel_type')
        start_time = data['start_time']
        end_time = data['end_time']

        # Get activity
        from apps.activities.models import Activity
        try:
            activity = Activity.objects.get(id=activity_id)
        except Activity.DoesNotExist:
            return Response({'error': 'Activity not found'}, status=status.HTTP_404_NOT_FOUND)

        # Find available vehicles
        vehicle_query = Vehicle.objects.filter(
            status='available',
            category=vehicle_category,
            seating_capacity__gte=required_capacity
        )

        if preferred_fuel:
            vehicle_query = vehicle_query.filter(fuel_type=preferred_fuel)

        # Exclude vehicles with overlapping assignments
        overlapping_assignments = VehicleAssignment.objects.filter(
            Q(departure_time__range=(start_time, end_time)) |
            Q(estimated_return__range=(start_time, end_time)) |
            Q(Q(departure_time__lte=start_time) & Q(estimated_return__gte=end_time)),
            status__in=['scheduled', 'in_transit']
        ).values_list('vehicle_id', flat=True)

        vehicle_query = vehicle_query.exclude(id__in=overlapping_assignments)

        # Find available drivers
        driver_query = Driver.objects.filter(
            status='available',
            current_vehicle__isnull=True
        )

        # Exclude drivers with overlapping assignments
        overlapping_drivers = VehicleAssignment.objects.filter(
            Q(departure_time__range=(start_time, end_time)) |
            Q(estimated_return__range=(start_time, end_time)) |
            Q(Q(departure_time__lte=start_time) & Q(estimated_return__gte=end_time)),
            status__in=['scheduled', 'in_transit']
        ).values_list('driver_id', flat=True)

        driver_query = driver_query.exclude(id__in=overlapping_drivers)

        # Score and select best match
        best_vehicle = None
        best_driver = None
        best_score = -1

        for vehicle in vehicle_query:
            for driver in driver_query:
                score = 0

                # Prefer vehicles closer to activity location (if office assigned)
                if vehicle.assigned_office:
                    score += 10

                # Prefer drivers with more experience
                score += min(driver.years_experience, 10)

                # Prefer higher rated drivers
                score += float(driver.rating) * 2

                # Prefer vehicles with lower mileage (newer/less used)
                score += max(0, 100 - float(vehicle.current_mileage) / 1000)

                if score > best_score:
                    best_score = score
                    best_vehicle = vehicle
                    best_driver = driver

        if not best_vehicle or not best_driver:
            return Response({
                'error': 'No suitable vehicle/driver available for the requested time',
                'available_vehicles': VehicleListSerializer(vehicle_query, many=True).data,
                'available_drivers': DriverListSerializer(driver_query, many=True).data
            }, status=status.HTTP_400_BAD_REQUEST)

        # Create assignment
        assignment = VehicleAssignment.objects.create(
            vehicle=best_vehicle,
            driver=best_driver,
            activity=activity,
            assigned_by=request.user,
            departure_time=start_time,
            estimated_return=end_time,
            status='scheduled'
        )

        # Update vehicle and driver status
        best_vehicle.status = 'reserved'
        best_vehicle.assigned_driver = best_driver
        best_vehicle.save()

        best_driver.status = 'assigned'
        best_driver.current_vehicle = best_vehicle
        best_driver.save()

        # Update activity
        activity.vehicle_assigned = best_vehicle
        activity.driver_assigned = best_driver
        activity.save()

        # Notify
        create_notification(
            user=activity.created_by,
            title="Vehicle Assigned",
            message=f"Vehicle {best_vehicle.registration_number} with driver {best_driver.full_name} assigned to {activity.title}",
            notification_type='vehicle_assignment',
            related_object=activity
        )

        return Response({
            'message': 'Vehicle and driver auto-assigned',
            'assignment': VehicleAssignmentSerializer(assignment, context={'request': request}).data,
            'vehicle_score': best_score
        })

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Vehicle fleet statistics"""
        from django.db.models import Avg, Sum

        stats = {
            'total_vehicles': Vehicle.objects.count(),
            'by_status': dict(Vehicle.objects.values('status').annotate(count=Count('id')).values_list('status', 'count')),
            'by_category': dict(Vehicle.objects.values('category').annotate(count=Count('id')).values_list('category', 'count')),
            'by_fuel_type': dict(Vehicle.objects.values('fuel_type').annotate(count=Count('id')).values_list('fuel_type', 'count')),
            'total_mileage': str(Vehicle.objects.aggregate(total=Sum('current_mileage'))['total'] or 0),
            'avg_mileage': str(Vehicle.objects.aggregate(avg=Avg('current_mileage'))['avg'] or 0),
            'available': Vehicle.objects.filter(status='available').count(),
            'in_use': Vehicle.objects.filter(status='in_use').count(),
            'maintenance': Vehicle.objects.filter(status='maintenance').count(),
            'needing_maintenance': Vehicle.objects.filter(next_service_due__lte=date.today()).count(),
            'insurance_expiring': Vehicle.objects.filter(insurance_expiry__lte=date.today()).count(),
        }

        return Response(stats)


class DriverViewSet(viewsets.ModelViewSet):
    """Driver management"""
    queryset = Driver.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'license_type']
    search_fields = ['first_name', 'last_name', 'license_number', 'phone_number']
    ordering_fields = ['last_name', 'rating', 'total_trips']

    def get_serializer_class(self):
        if self.action == 'create':
            return DriverCreateSerializer
        elif self.action == 'retrieve':
            return DriverDetailSerializer
        return DriverListSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdmin() | IsFinanceManager()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'])
    def available(self, request):
        """Get available drivers"""
        drivers = Driver.objects.filter(status='available', current_vehicle__isnull=True)
        serializer = DriverListSerializer(drivers, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def assign_vehicle(self, request, pk=None):
        """Manually assign vehicle to driver"""
        driver = self.get_object()
        vehicle_id = request.data.get('vehicle_id')

        try:
            vehicle = Vehicle.objects.get(id=vehicle_id)
        except Vehicle.DoesNotExist:
            return Response({'error': 'Vehicle not found'}, status=status.HTTP_404_NOT_FOUND)

        if vehicle.status not in ['available', 'reserved']:
            return Response({'error': f'Vehicle is {vehicle.status}'}, status=status.HTTP_400_BAD_REQUEST)

        # Unassign current vehicle if any
        if driver.current_vehicle:
            driver.current_vehicle.assigned_driver = None
            driver.current_vehicle.status = 'available'
            driver.current_vehicle.save()

        driver.current_vehicle = vehicle
        driver.status = 'assigned'
        driver.save()

        vehicle.assigned_driver = driver
        vehicle.status = 'reserved'
        vehicle.save()

        return Response({
            'message': f'Driver {driver.full_name} assigned to vehicle {vehicle.registration_number}',
            'driver': DriverDetailSerializer(driver).data
        })

    @action(detail=True, methods=['post'])
    def unassign_vehicle(self, request, pk=None):
        """Unassign vehicle from driver"""
        driver = self.get_object()

        if driver.current_vehicle:
            vehicle = driver.current_vehicle
            vehicle.assigned_driver = None
            vehicle.status = 'available'
            vehicle.save()

            driver.current_vehicle = None
            driver.status = 'available'
            driver.save()

            return Response({'message': f'Driver {driver.full_name} unassigned from vehicle'})

        return Response({'error': 'Driver has no assigned vehicle'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Driver statistics"""
        from django.db.models import Avg

        stats = {
            'total_drivers': Driver.objects.count(),
            'by_status': dict(Driver.objects.values('status').annotate(count=Count('id')).values_list('status', 'count')),
            'by_license_type': dict(Driver.objects.values('license_type').annotate(count=Count('id')).values_list('license_type', 'count')),
            'avg_rating': str(Driver.objects.aggregate(avg=Avg('rating'))['avg'] or 0),
            'total_trips': Driver.objects.aggregate(total=Sum('total_trips'))['total'] or 0,
            'available': Driver.objects.filter(status='available').count(),
            'on_leave': Driver.objects.filter(status='on_leave').count(),
            'license_expiring': Driver.objects.filter(license_expiry__lte=date.today()).count(),
        }

        return Response(stats)


class VehicleAssignmentViewSet(viewsets.ModelViewSet):
    """Vehicle assignment management"""
    queryset = VehicleAssignment.objects.all()
    serializer_class = VehicleAssignmentSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'vehicle', 'driver', 'activity']
    ordering_fields = ['assigned_at', 'departure_time']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdmin() | IsSupervisor() | IsFinanceManager()]
        return [IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == 'create':
            return VehicleAssignmentCreateSerializer
        return VehicleAssignmentSerializer

    @action(detail=True, methods=['post'])
    def start_trip(self, request, pk=None):
        """Mark assignment as in transit"""
        assignment = self.get_object()

        if assignment.status != 'scheduled':
            return Response({'error': 'Assignment must be scheduled'}, status=status.HTTP_400_BAD_REQUEST)

        assignment.status = 'in_transit'
        assignment.departure_time = timezone.now()
        assignment.save()

        # Update vehicle
        assignment.vehicle.status = 'in_use'
        assignment.vehicle.save()

        # Create trip log
        VehicleTripLog.objects.create(
            vehicle=assignment.vehicle,
            driver=assignment.driver,
            assignment=assignment,
            start_time=timezone.now(),
            start_mileage=assignment.vehicle.current_mileage,
            start_location=request.data.get('start_location', 'Office'),
            end_location=assignment.activity.location if assignment.activity else 'Unknown',
            purpose=f"Activity: {assignment.activity.title}" if assignment.activity else 'General'
        )

        return Response({
            'message': 'Trip started',
            'assignment': VehicleAssignmentSerializer(assignment, context={'request': request}).data
        })

    @action(detail=True, methods=['post'])
    def end_trip(self, request, pk=None):
        """Mark assignment as completed"""
        assignment = self.get_object()

        if assignment.status != 'in_transit':
            return Response({'error': 'Assignment must be in transit'}, status=status.HTTP_400_BAD_REQUEST)

        end_mileage = request.data.get('end_mileage')
        if not end_mileage:
            return Response({'error': 'End mileage required'}, status=status.HTTP_400_BAD_REQUEST)

        assignment.status = 'completed'
        assignment.actual_return = timezone.now()
        assignment.save()

        # Update vehicle
        vehicle = assignment.vehicle
        vehicle.status = 'available'
        vehicle.current_mileage = end_mileage
        vehicle.assigned_driver = None
        vehicle.save()

        # Update driver
        driver = assignment.driver
        driver.status = 'available'
        driver.current_vehicle = None
        driver.total_trips += 1
        driver.save()

        # Update trip log
        trip_log = VehicleTripLog.objects.filter(assignment=assignment).first()
        if trip_log:
            trip_log.end_time = timezone.now()
            trip_log.end_mileage = end_mileage
            trip_log.distance = float(end_mileage) - float(trip_log.start_mileage)
            trip_log.save()

        return Response({
            'message': 'Trip completed',
            'distance': trip_log.distance if trip_log else None,
            'assignment': VehicleAssignmentSerializer(assignment, context={'request': request}).data
        })


class VehicleTripLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Trip logs - read only"""
    queryset = VehicleTripLog.objects.all()
    serializer_class = VehicleTripLogSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['vehicle', 'driver']
    ordering_fields = ['start_time']


class MaintenanceRecordViewSet(viewsets.ModelViewSet):
    """Maintenance record management"""
    queryset = MaintenanceRecord.objects.all()
    serializer_class = MaintenanceRecordSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['vehicle', 'status', 'maintenance_type']
    ordering_fields = ['service_date', 'total_cost']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdmin() | IsFinanceManager()]
        return super().get_permissions()

    def get_serializer_class(self):
        if self.action == 'create':
            return MaintenanceRecordCreateSerializer
        return MaintenanceRecordSerializer

    def perform_create(self, serializer):
        record = serializer.save(performed_by=self.request.user)

        # Update vehicle next service date
        vehicle = record.vehicle
        if record.next_service_date:
            vehicle.next_service_due = record.next_service_date
        if record.next_service_mileage:
            # Just store in notes or create alert
            pass

        if record.status == 'in_progress':
            vehicle.status = 'maintenance'
        elif record.status == 'completed':
            vehicle.status = 'available'

        vehicle.save()

    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Get upcoming maintenance"""
        from datetime import timedelta

        upcoming = MaintenanceRecord.objects.filter(
            status__in=['scheduled', 'in_progress'],
            service_date__lte=date.today() + timedelta(days=30)
        ).order_by('service_date')

        serializer = MaintenanceRecordSerializer(upcoming, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Maintenance statistics"""
        from django.db.models import Sum, Avg

        stats = {
            'total_records': MaintenanceRecord.objects.count(),
            'by_status': dict(MaintenanceRecord.objects.values('status').annotate(count=Count('id')).values_list('status', 'count')),
            'by_type': dict(MaintenanceRecord.objects.values('maintenance_type').annotate(count=Count('id')).values_list('maintenance_type', 'count')),
            'total_cost': str(MaintenanceRecord.objects.aggregate(total=Sum('total_cost'))['total'] or 0),
            'avg_cost': str(MaintenanceRecord.objects.aggregate(avg=Avg('total_cost'))['avg'] or 0),
            'scheduled': MaintenanceRecord.objects.filter(status='scheduled').count(),
            'in_progress': MaintenanceRecord.objects.filter(status='in_progress').count(),
        }

        return Response(stats)
