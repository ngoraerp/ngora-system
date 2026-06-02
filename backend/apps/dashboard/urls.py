"""
NGORA Dashboard URLs
"""
from django.urls import path
from .views import (
    employee_dashboard, supervisor_dashboard, director_dashboard,
    ceo_dashboard, hr_dashboard, finance_dashboard, system_health
)

urlpatterns = [
    path('employee/', employee_dashboard, name='employee-dashboard'),
    path('supervisor/', supervisor_dashboard, name='supervisor-dashboard'),
    path('director/', director_dashboard, name='director-dashboard'),
    path('ceo/', ceo_dashboard, name='ceo-dashboard'),
    path('hr/', hr_dashboard, name='hr-dashboard'),
    path('finance/', finance_dashboard, name='finance-dashboard'),
    path('health/', system_health, name='system-health'),
]
