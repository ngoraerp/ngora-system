"""
NGORA Audit Middleware
Automatically logs all API requests
"""
import json
import time
import uuid
from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone

from .models import AuditLog, SecurityEvent


class AuditMiddleware(MiddlewareMixin):
    """Middleware to audit all API requests"""

    EXCLUDED_PATHS = [
        '/api/docs/',
        '/api/redoc/',
        '/static/',
        '/media/',
        '/health/',
        '/favicon.ico',
    ]

    EXCLUDED_METHODS = ['GET']  # Only log GET for sensitive endpoints

    SENSITIVE_FIELDS = ['password', 'token', 'secret', 'credit_card', 'ssn', 'bank_account']

    def process_request(self, request):
        request.audit_start_time = time.time()
        request.audit_id = str(uuid.uuid4())
        return None

    def process_response(self, request, response):
        # Skip excluded paths
        path = request.path
        if any(path.startswith(excluded) for excluded in self.EXCLUDED_PATHS):
            return response

        # Skip GET requests for non-sensitive endpoints
        if request.method == 'GET' and not self._is_sensitive_endpoint(path):
            return response

        # Calculate duration
        duration = None
        if hasattr(request, 'audit_start_time'):
            duration = int((time.time() - request.audit_start_time) * 1000)

        # Get user info
        user = getattr(request, 'user', None)
        user_email = user.email if user and user.is_authenticated else 'anonymous'
        user_roles = []
        if user and user.is_authenticated:
            user_roles = [ur.role.name for ur in user.user_roles.all()]

        # Determine action type
        action = self._get_action_type(request.method)

        # Get request body (sanitized)
        request_body = self._sanitize_body(request)

        # Determine module
        module = self._get_module(path)

        # Get resource info
        resource_type, resource_id = self._get_resource_info(path)

        # Create audit log
        try:
            AuditLog.objects.create(
                user=user if user and user.is_authenticated else None,
                user_email=user_email,
                user_roles=user_roles,
                action=action,
                action_description=f"{request.method} {path}",
                module=module,
                resource_type=resource_type,
                resource_id=resource_id,
                before_state={},  # Would need to fetch before state for updates
                after_state={},  # Would need to fetch after state
                ip_address=self._get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
                request_method=request.method,
                request_path=path,
                request_body=request_body,
                success=response.status_code < 400,
                duration_ms=duration,
            )
        except Exception as e:
            # Don't let audit failures break the app
            print(f"Audit logging error: {e}")

        # Log security events for suspicious activity
        if response.status_code == 403:
            self._log_security_event(request, user, 'unauthorized_access', 'high')

        if response.status_code == 401:
            self._log_security_event(request, user, 'failed_login', 'medium')

        return response

    def _get_action_type(self, method):
        mapping = {
            'GET': 'view',
            'POST': 'create',
            'PUT': 'update',
            'PATCH': 'update',
            'DELETE': 'delete',
        }
        return mapping.get(method, 'other')

    def _is_sensitive_endpoint(self, path):
        sensitive_patterns = [
            '/api/auth/users/',
            '/api/hr/employees/',
            '/api/finance/payments/',
            '/api/reports/',
            '/api/activities/',
        ]
        return any(pattern in path for pattern in sensitive_patterns)

    def _sanitize_body(self, request):
        """Remove sensitive fields from request body"""
        try:
            if request.content_type == 'application/json' and request.body:
                body = json.loads(request.body)
                return self._redact_sensitive_fields(body)
        except:
            pass
        return {}

    def _redact_sensitive_fields(self, data):
        """Recursively redact sensitive fields"""
        if isinstance(data, dict):
            return {
                k: '[REDACTED]' if any(s in k.lower() for s in self.SENSITIVE_FIELDS) else self._redact_sensitive_fields(v)
                for k, v in data.items()
            }
        elif isinstance(data, list):
            return [self._redact_sensitive_fields(item) for item in data]
        return data

    def _get_module(self, path):
        if '/api/auth/' in path:
            return 'authentication'
        elif '/api/hr/' in path:
            return 'hr'
        elif '/api/attendance/' in path:
            return 'attendance'
        elif '/api/reports/' in path:
            return 'reports'
        elif '/api/activities/' in path:
            return 'activities'
        elif '/api/finance/' in path:
            return 'finance'
        elif '/api/vehicles/' in path:
            return 'vehicles'
        elif '/api/dashboard/' in path:
            return 'dashboard'
        return 'unknown'

    def _get_resource_info(self, path):
        """Extract resource type and ID from URL"""
        parts = path.strip('/').split('/')
        resource_type = ''
        resource_id = ''

        # Find resource type (usually after api/module/)
        if len(parts) >= 3:
            resource_type = parts[-2] if parts[-1] else parts[-1]
            # Check if last part is UUID
            last_part = parts[-1]
            if len(last_part) == 36 and '-' in last_part:
                resource_id = last_part
                resource_type = parts[-2] if len(parts) > 1 else ''

        return resource_type, resource_id

    def _get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')

    def _log_security_event(self, request, user, event_type, severity):
        try:
            SecurityEvent.objects.create(
                event_type=event_type,
                severity=severity,
                user=user if user and user.is_authenticated else None,
                user_email=user.email if user and user.is_authenticated else 'anonymous',
                description=f"{event_type} at {request.path}",
                details={'path': request.path, 'method': request.method},
                ip_address=self._get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')[:500]
            )
        except Exception as e:
            print(f"Security event logging error: {e}")
