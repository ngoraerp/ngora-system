"""
NGORA Activities URLs
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ActivityViewSet, ActivityStaffViewSet, ActivityBudgetViewSet

router = DefaultRouter()
router.register(r'activities', ActivityViewSet, basename='activity')
router.register(r'staff', ActivityStaffViewSet, basename='activity-staff')
router.register(r'budget', ActivityBudgetViewSet, basename='activity-budget')

urlpatterns = [
    path('', include(router.urls)),
]
