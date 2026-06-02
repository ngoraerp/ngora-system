"""
NGORA Authentication URLs
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UserViewSet, RoleViewSet, LoginView, LogoutView,
    PasswordChangeView, PasswordResetRequestView, PasswordResetConfirmView,
    SessionViewSet, get_user_permissions
)

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'roles', RoleViewSet, basename='role')
router.register(r'sessions', SessionViewSet, basename='session')

urlpatterns = [
    path('', include(router.urls)),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('password/change/', PasswordChangeView.as_view(), name='password-change'),
    path('password/reset-request/', PasswordResetRequestView.as_view(), name='password-reset-request'),
    path('password/reset-confirm/', PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
    path('permissions/', get_user_permissions, name='user-permissions'),
]
