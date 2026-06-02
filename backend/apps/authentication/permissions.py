"""
NGORA Custom Permissions - Separation of Duties Enforcement
"""
from rest_framework import permissions
from django.core.exceptions import PermissionDenied


class IsHRManager(permissions.BasePermission):
    """Only HR Managers can approve HR actions"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_hr_manager()


class IsHROfficer(permissions.BasePermission):
    """HR Officers can create employee records"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_hr_officer()


class IsHRStaff(permissions.BasePermission):
    """Either HR Officer or HR Manager"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_hr_officer() or request.user.is_hr_manager()
        )


class IsFinanceManager(permissions.BasePermission):
    """Finance Manager for budget and payment approvals"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_finance_manager()


class IsDirector(permissions.BasePermission):
    """Director for strategic approvals"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_director()


class IsCEO(permissions.BasePermission):
    """CEO - final authority"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_ceo()


class IsSupervisor(permissions.BasePermission):
    """Supervisor/Manager for team oversight"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_supervisor()


class IsAdmin(permissions.BasePermission):
    """System Admin"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_staff


class NoSelfApproval(permissions.BasePermission):
    """Prevent users from approving their own submissions"""
    def has_object_permission(self, request, view, obj):
        # Check if the object has a 'submitted_by' or 'created_by' field
        creator = getattr(obj, 'submitted_by', None) or getattr(obj, 'created_by', None)
        if creator and creator == request.user:
            return False
        return True


class IsOwnerOrManager(permissions.BasePermission):
    """Owner can view, manager can view team"""
    def has_object_permission(self, request, view, obj):
        user = request.user
        if hasattr(obj, 'user') and obj.user == user:
            return True
        if hasattr(obj, 'employee') and obj.employee.user == user:
            return True
        if user.is_supervisor() and hasattr(obj, 'employee'):
            # Check if employee is in supervisor's team
            return obj.employee.supervisor == user
        if user.is_director() or user.is_ceo() or user.is_hr_manager():
            return True
        return False


class ReadOnlyUnlessAdmin(permissions.BasePermission):
    """Read for all, write only for admin"""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user.is_authenticated
        return request.user.is_authenticated and request.user.is_staff


class SeparationOfDuties(permissions.BasePermission):
    """
    Enforce that no single user controls a full process.
    Data Entry -> Validation -> Financial -> Strategic -> Final Approval
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False

        # Map view actions to required roles
        action_roles = {
            'create': ['employee', 'hr_officer'],
            'update': ['employee', 'hr_officer', 'supervisor'],
            'partial_update': ['employee', 'hr_officer', 'supervisor'],
            'destroy': ['admin'],
            'approve': ['hr_manager', 'finance_manager', 'director', 'ceo'],
            'reject': ['hr_manager', 'finance_manager', 'director', 'ceo'],
            'validate': ['supervisor', 'hr_officer'],
        }

        action = getattr(view, 'action', request.method.lower())
        required = action_roles.get(action, [])

        if not required:
            return True

        user_roles = [ur.role.name for ur in request.user.user_roles.all()]
        return any(role in user_roles for role in required)
