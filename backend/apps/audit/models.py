"""
NGORA Audit & Logging System
Every action recorded: User, Action, Timestamp, Before/After state
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
import uuid

User = get_user_model()


class AuditLog(models.Model):
    """Comprehensive audit trail"""
    ACTION_TYPES = [
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('view', 'View'),
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('approve', 'Approve'),
        ('reject', 'Reject'),
        ('export', 'Export'),
        ('import', 'Import'),
        ('download', 'Download'),
        ('print', 'Print'),
        ('share', 'Share'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Who
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='audit_logs')
    user_email = models.EmailField(blank=True, help_text="Snapshot of user email")
    user_roles = models.JSONField(default=list, help_text="Snapshot of user roles at time of action")

    # What
    action = models.CharField(max_length=20, choices=ACTION_TYPES)
    action_description = models.TextField(blank=True)

    # Where
    module = models.CharField(max_length=50, help_text="System module")
    resource_type = models.CharField(max_length=100, help_text="Model name")
    resource_id = models.CharField(max_length=100, blank=True)

    # Related object (generic)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, null=True, blank=True)
    object_id = models.UUIDField(null=True, blank=True)
    related_object = GenericForeignKey('content_type', 'object_id')

    # Before/After state
    before_state = models.JSONField(default=dict, null=True, blank=True, help_text="State before action")
    after_state = models.JSONField(default=dict, null=True, blank=True, help_text="State after action")
    changes = models.JSONField(default=dict, help_text="Computed diff")

    # Context
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    request_method = models.CharField(max_length=10, blank=True)
    request_path = models.CharField(max_length=500, blank=True)
    request_body = models.JSONField(default=dict, null=True, blank=True)

    # Status
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True)

    # Timestamp
    timestamp = models.DateTimeField(auto_now_add=True)
    duration_ms = models.IntegerField(null=True, blank=True, help_text="Request duration in milliseconds")

    class Meta:
        db_table = 'audit_logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['action', 'timestamp']),
            models.Index(fields=['module', 'timestamp']),
            models.Index(fields=['resource_type', 'resource_id']),
        ]

    def __str__(self):
        return f"{self.user_email} - {self.action} - {self.module} - {self.timestamp}"


class DataChangeRequest(models.Model):
    """Track sensitive data change requests"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('executed', 'Executed'),
        ('cancelled', 'Cancelled'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    requested_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='data_change_requests')
    requested_at = models.DateTimeField(auto_now_add=True)

    module = models.CharField(max_length=50)
    resource_type = models.CharField(max_length=100)
    resource_id = models.CharField(max_length=100)

    proposed_changes = models.JSONField(help_text="Proposed changes with before/after")
    reason = models.TextField()

    # Approval
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_data_changes')
    approved_at = models.DateTimeField(null=True, blank=True)
    approval_comments = models.TextField(blank=True)

    # Execution
    executed_at = models.DateTimeField(null=True, blank=True)
    executed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='executed_data_changes')
    execution_log = models.TextField(blank=True)

    class Meta:
        db_table = 'data_change_requests'
        ordering = ['-requested_at']


class SecurityEvent(models.Model):
    """Security-related events"""
    EVENT_TYPES = [
        ('failed_login', 'Failed Login'),
        ('password_change', 'Password Change'),
        ('role_change', 'Role Change'),
        ('permission_change', 'Permission Change'),
        ('suspicious_activity', 'Suspicious Activity'),
        ('data_export', 'Data Export'),
        ('bulk_delete', 'Bulk Delete'),
        ('unauthorized_access', 'Unauthorized Access'),
        ('session_timeout', 'Session Timeout'),
        ('mfa_triggered', 'MFA Triggered'),
    ]

    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event_type = models.CharField(max_length=30, choices=EVENT_TYPES)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='medium')

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    user_email = models.EmailField(blank=True)

    description = models.TextField()
    details = models.JSONField(default=dict)

    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)

    resolved = models.BooleanField(default=False)
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_security_events')
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolution_notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'security_events'
        ordering = ['-created_at']
