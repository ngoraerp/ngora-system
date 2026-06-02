"""
NGORA Attendance URLs
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import OfficeViewSet, EmployeeOfficeAssignmentViewSet, AttendanceLogViewSet, AttendanceSummaryViewSet, LeaveRequestViewSet

router = DefaultRouter()
router.register(r'offices', OfficeViewSet, basename='office')
router.register(r'assignments', EmployeeOfficeAssignmentViewSet, basename='assignment')
router.register(r'logs', AttendanceLogViewSet, basename='attendance-log')
router.register(r'summaries', AttendanceSummaryViewSet, basename='attendance-summary')
router.register(r'leave', LeaveRequestViewSet, basename='leave')

urlpatterns = [
    path('', include(router.urls)),
]
