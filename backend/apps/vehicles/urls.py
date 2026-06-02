"""
NGORA Vehicles URLs
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import VehicleViewSet, DriverViewSet, VehicleAssignmentViewSet, VehicleTripLogViewSet, MaintenanceRecordViewSet

router = DefaultRouter()
router.register(r'vehicles', VehicleViewSet, basename='vehicle')
router.register(r'drivers', DriverViewSet, basename='driver')
router.register(r'assignments', VehicleAssignmentViewSet, basename='vehicle-assignment')
router.register(r'trip-logs', VehicleTripLogViewSet, basename='trip-log')
router.register(r'maintenance', MaintenanceRecordViewSet, basename='maintenance')

urlpatterns = [
    path('', include(router.urls)),
]
