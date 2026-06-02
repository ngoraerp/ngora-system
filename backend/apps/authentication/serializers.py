"""
NGORA Authentication Serializers
"""
from rest_framework import serializers
from django.contrib.auth import authenticate
from django.utils import timezone
from django.core.validators import validate_email
from .models import User, Role, UserRole, PasswordResetToken, LoginAudit, UserSession


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ['id', 'name', 'description', 'permissions', 'created_at']
        read_only_fields = ['id', 'created_at']


class UserRoleSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source='role.name', read_only=True)
    role_display = serializers.CharField(source='role.get_name_display', read_only=True)

    class Meta:
        model = UserRole
        fields = ['id', 'role', 'role_name', 'role_display', 'is_primary', 'assigned_at', 'expires_at']


class UserListSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()
    full_name = serializers.CharField(source='get_full_name', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'email', 'username', 'full_name', 'first_name', 'last_name', 
                  'phone_number', 'department', 'is_active', 'roles', 'date_joined', 'last_login']

    def get_roles(self, obj):
        return [{
            'id': str(ur.role.id),
            'name': ur.role.name,
            'display': ur.role.get_name_display(),
            'is_primary': ur.is_primary
        } for ur in obj.user_roles.filter(is_active=True)]


class UserDetailSerializer(serializers.ModelSerializer):
    roles = UserRoleSerializer(source='user_roles', many=True, read_only=True)
    full_name = serializers.CharField(source='get_full_name', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'email', 'username', 'full_name', 'first_name', 'last_name',
                  'phone_number', 'department', 'profile_picture', 'is_active', 
                  'is_staff', 'roles', 'date_joined', 'last_login', 'mfa_enabled']
        read_only_fields = ['id', 'date_joined', 'last_login']


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    roles = serializers.ListField(child=serializers.UUIDField(), write_only=True, required=False)

    class Meta:
        model = User
        fields = ['email', 'username', 'first_name', 'last_name', 'phone_number',
                  'department', 'password', 'roles']

    def validate_email(self, value):
        validate_email(value)
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Email already registered")
        return value.lower()

    def create(self, validated_data):
        roles_data = validated_data.pop('roles', [])
        password = validated_data.pop('password')

        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()

        # Assign default employee role + any specified roles
        default_role = Role.objects.get(name='employee')
        UserRole.objects.create(user=user, role=default_role, is_primary=True)

        for role_id in roles_data:
            role = Role.objects.get(id=role_id)
            if not UserRole.objects.filter(user=user, role=role).exists():
                UserRole.objects.create(user=user, role=role)

        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone_number', 'department', 
                  'profile_picture', 'is_active', 'mfa_enabled']


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    device_info = serializers.CharField(required=False, allow_blank=True)

    def validate(self, data):
        email = data.get('email').lower()
        password = data.get('password')

        if not email or not password:
            raise serializers.ValidationError("Email and password required")

        user = authenticate(username=email, password=password)

        if not user:
            # Log failed attempt
            LoginAudit.objects.create(
                email_attempted=email,
                success=False,
                failure_reason='Invalid credentials',
                ip_address=self.context.get('ip_address'),
                user_agent=self.context.get('user_agent')
            )
            raise serializers.ValidationError("Invalid email or password")

        if not user.is_active:
            LoginAudit.objects.create(
                user=user,
                email_attempted=email,
                success=False,
                failure_reason='Account disabled',
                ip_address=self.context.get('ip_address'),
                user_agent=self.context.get('user_agent')
            )
            raise serializers.ValidationError("Account is disabled")

        if user.locked_until and user.locked_until > timezone.now():
            raise serializers.ValidationError(f"Account locked until {user.locked_until}")

        data['user'] = user
        return data


class PasswordChangeSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, data):
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError("Passwords do not match")
        return data


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not User.objects.filter(email__iexact=value, is_active=True).exists():
            raise serializers.ValidationError("No active account found with this email")
        return value.lower()


class PasswordResetConfirmSerializer(serializers.Serializer):
    email = serializers.EmailField()
    token = serializers.CharField(max_length=6)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate(self, data):
        try:
            user = User.objects.get(email__iexact=data['email'])
            token = PasswordResetToken.objects.get(
                user=user,
                token=data['token'],
                used=False,
                expires_at__gt=timezone.now()
            )
            data['user'] = user
            data['token_obj'] = token
        except (User.DoesNotExist, PasswordResetToken.DoesNotExist):
            raise serializers.ValidationError("Invalid or expired token")
        return data


class TokenRefreshSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class SessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSession
        fields = ['id', 'device_info', 'ip_address', 'created_at', 'last_activity', 'expires_at', 'is_active']
        read_only_fields = ['id', 'created_at', 'last_activity']
