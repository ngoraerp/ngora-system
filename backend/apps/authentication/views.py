"""
NGORA Authentication Views
"""
from rest_framework import generics, status, viewsets
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db import transaction
from django.core.mail import send_mail
import random
import uuid

from .models import User, Role, UserRole, PasswordResetToken, LoginAudit, UserSession
from .serializers import (
    UserListSerializer, UserDetailSerializer, UserCreateSerializer, UserUpdateSerializer,
    LoginSerializer, PasswordChangeSerializer, PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer, RoleSerializer, SessionSerializer
)
from .permissions import IsAdmin, IsHRManager, IsHRStaff

User = get_user_model()


class RoleViewSet(viewsets.ReadOnlyModelViewSet):
    """System roles - read only for most users"""
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdmin()]
        return super().get_permissions()


class UserViewSet(viewsets.ModelViewSet):
    """User management with role-based access"""
    queryset = User.objects.all()

    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return UserUpdateSerializer
        elif self.action == 'retrieve':
            return UserDetailSerializer
        return UserListSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [IsHRStaff()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [IsHRManager() | IsAdmin()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.is_ceo() or user.is_staff:
            return User.objects.all()
        elif user.is_director():
            return User.objects.filter(department=user.department)
        elif user.is_supervisor():
            return User.objects.filter(department=user.department)
        return User.objects.filter(id=user.id)

    @action(detail=True, methods=['post'], permission_classes=[IsHRManager | IsAdmin])
    def assign_role(self, request, pk=None):
        """Assign role to user (HR Manager only)"""
        user = self.get_object()
        role_id = request.data.get('role_id')
        is_primary = request.data.get('is_primary', False)

        try:
            role = Role.objects.get(id=role_id)
        except Role.DoesNotExist:
            return Response({'error': 'Role not found'}, status=status.HTTP_404_NOT_FOUND)

        if is_primary:
            UserRole.objects.filter(user=user, is_primary=True).update(is_primary=False)

        user_role, created = UserRole.objects.get_or_create(
            user=user, role=role,
            defaults={'is_primary': is_primary, 'assigned_by': request.user}
        )

        if not created:
            user_role.is_primary = is_primary
            user_role.save()

        return Response({
            'message': f'Role {role.name} assigned to {user.get_full_name()}',
            'role': RoleSerializer(role).data
        })

    @action(detail=True, methods=['post'], permission_classes=[IsHRManager | IsAdmin])
    def remove_role(self, request, pk=None):
        """Remove role from user"""
        user = self.get_object()
        role_id = request.data.get('role_id')

        try:
            user_role = UserRole.objects.get(user=user, role_id=role_id)
            role_name = user_role.role.name
            user_role.delete()
            return Response({'message': f'Role {role_name} removed from {user.get_full_name()}'})
        except UserRole.DoesNotExist:
            return Response({'error': 'Role assignment not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user profile"""
        serializer = UserDetailSerializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=['patch'])
    def update_profile(self, request):
        """Update own profile"""
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class LoginView(generics.GenericAPIView):
    """JWT Login with audit logging"""
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = self.get_serializer(
            data=request.data,
            context={
                'ip_address': self.get_client_ip(request),
                'user_agent': request.META.get('HTTP_USER_AGENT', '')
            }
        )
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']

        # Reset failed attempts on success
        user.failed_login_attempts = 0
        user.last_login = timezone.now()
        user.save()

        # Log successful login
        LoginAudit.objects.create(
            user=user,
            email_attempted=user.email,
            success=True,
            ip_address=self.get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )

        # Create session
        refresh = RefreshToken.for_user(user)
        session = UserSession.objects.create(
            user=user,
            token=str(refresh.access_token),
            device_info=request.data.get('device_info', ''),
            ip_address=self.get_client_ip(request),
            expires_at=timezone.now() + timezone.timedelta(days=7)
        )

        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': UserDetailSerializer(user).data,
            'session_id': str(session.id)
        })

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')


class LogoutView(generics.GenericAPIView):
    """Logout and invalidate session"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            token = RefreshToken(refresh_token)
            token.blacklist()

            # Deactivate session
            UserSession.objects.filter(
                user=request.user,
                token__contains=str(token.access_token)[:50]
            ).update(is_active=False)

            return Response({'message': 'Successfully logged out'})
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class PasswordChangeView(generics.GenericAPIView):
    """Change password (authenticated)"""
    serializer_class = PasswordChangeSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        if not user.check_password(serializer.validated_data['current_password']):
            return Response({'error': 'Current password is incorrect'}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(serializer.validated_data['new_password'])
        user.password_changed_at = timezone.now()
        user.save()

        # Invalidate all other sessions
        UserSession.objects.filter(user=user).exclude(
            token__contains=request.auth.token[:50] if hasattr(request, 'auth') else ''
        ).update(is_active=False)

        return Response({'message': 'Password changed successfully'})


class PasswordResetRequestView(generics.GenericAPIView):
    """Request password reset OTP"""
    serializer_class = PasswordResetRequestSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        user = User.objects.get(email=email)

        # Generate 6-digit OTP
        otp = ''.join([str(random.randint(0, 9)) for _ in range(6)])

        # Invalidate old tokens
        PasswordResetToken.objects.filter(user=user, used=False).update(used=True)

        # Create new token
        token = PasswordResetToken.objects.create(
            user=user,
            token=otp,
            expires_at=timezone.now() + timezone.timedelta(hours=1),
            ip_address=self.get_client_ip(request)
        )

        # Send email (in production, use Celery)
        try:
            send_mail(
                subject='NGORA Password Reset OTP',
                message=f'Your password reset code is: {otp}. Valid for 1 hour.',
                from_email='noreply@ngora.org',
                recipient_list=[email],
                fail_silently=True
            )
        except Exception:
            pass

        return Response({
            'message': 'Password reset code sent to email',
            'expires_in': '1 hour'
        })

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')


class PasswordResetConfirmView(generics.GenericAPIView):
    """Confirm password reset with OTP"""
    serializer_class = PasswordResetConfirmSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']
        token_obj = serializer.validated_data['token_obj']
        new_password = serializer.validated_data['new_password']

        user.set_password(new_password)
        user.password_changed_at = timezone.now()
        user.failed_login_attempts = 0
        user.locked_until = None
        user.save()

        token_obj.used = True
        token_obj.save()

        # Invalidate all sessions
        UserSession.objects.filter(user=user).update(is_active=False)

        return Response({'message': 'Password reset successful'})


class SessionViewSet(viewsets.ReadOnlyModelViewSet):
    """Manage active sessions"""
    serializer_class = SessionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserSession.objects.filter(user=self.request.user, is_active=True)

    @action(detail=True, methods=['post'])
    def revoke(self, request, pk=None):
        """Revoke a specific session"""
        session = self.get_object()
        if session.user != request.user and not request.user.is_staff:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        session.is_active = False
        session.save()
        return Response({'message': 'Session revoked'})

    @action(detail=False, methods=['post'])
    def revoke_all(self, request):
        """Revoke all sessions except current"""
        current_token = str(request.auth)[:50] if hasattr(request, 'auth') else ''
        UserSession.objects.filter(user=request.user).exclude(
            token__startswith=current_token
        ).update(is_active=False)
        return Response({'message': 'All other sessions revoked'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_permissions(request):
    """Get current user's permissions"""
    user = request.user
    roles = [{
        'id': str(ur.role.id),
        'name': ur.role.name,
        'display': ur.role.get_name_display(),
        'is_primary': ur.is_primary,
        'permissions': ur.role.permissions
    } for ur in user.user_roles.all()]

    return Response({
        'user_id': str(user.id),
        'roles': roles,
        'is_staff': user.is_staff,
        'is_superuser': user.is_superuser,
        'permissions': {
            'can_create_employee': user.is_hr_officer(),
            'can_approve_employee': user.is_hr_manager(),
            'can_approve_finance': user.is_finance_manager(),
            'can_approve_strategic': user.is_director(),
            'can_final_approve': user.is_ceo(),
            'can_manage_system': user.is_staff,
        }
    })
