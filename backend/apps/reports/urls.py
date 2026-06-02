"""
NGORA Reports URLs
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EmployeeReportViewSet, ReportReviewViewSet, ReportFileViewSet

router = DefaultRouter()
router.register(r'reports', EmployeeReportViewSet, basename='report')
router.register(r'reviews', ReportReviewViewSet, basename='review')
router.register(r'files', ReportFileViewSet, basename='report-file')

urlpatterns = [
    path('', include(router.urls)),
]
