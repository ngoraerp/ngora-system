"""
NGORA Notification System
Triggered for: reports, activities, attendance, vehicles, payments
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
import uuid

User = get_user_model()


class Notification(models.Model):
    """System notifications"""
    NOTIFICATION_TYPES = [
        ('report_submission', 'Report Submission'),
        ('report_review', 'Report Review'),
        ('report_status', 'Report Status Update'),
        ('activity_approval', 'Activity Approval'),
        ('activity_status', 'Activity Status Update'),
        ('attendance_alert', 'Attendance Alert'),
        ('vehicle_assignment', 'Vehicle Assignment'),
        ('vehicle_maintenance', 'Vehicle Maintenance'),
        ('payment_request', 'Payment Request'),
        ('payment_approval', 'Payment Approval'),
        ('payment_status', 'Payment Status Update'),
        ('expense_claim', 'Expense Claim'),
        ('expense_status', 'Expense Status Update'),
        ('leave_request', 'Leave Request'),
        ('leave_status', 'Leave Status Update'),
        ('hr_action', 'HR Action'),
        ('system', 'System Notification'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')

    title = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(max_length=30, choices=NOTIFICATION_TYPES)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='normal')

    # Generic relation to related object
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, null=True, blank=True)
    object_id = models.UUIDField(null=True, blank=True)
    related_object = GenericForeignKey('content_type', 'object_id')

    # Status
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)

    # Delivery
    email_sent = models.BooleanField(default=False)
    push_sent = models.BooleanField(default=False)
    sms_sent = models.BooleanField(default=False)

    # Action URL
    action_url = models.CharField(max_length=500, blank=True, help_text="Frontend route for action")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.title}"


class NotificationPreference(models.Model):
    """User notification preferences"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='notification_preferences')

    email_enabled = models.BooleanField(default=True)
    push_enabled = models.BooleanField(default=True)
    sms_enabled = models.BooleanField(default=False)

    # Type preferences
    report_notifications = models.BooleanField(default=True)
    activity_notifications = models.BooleanField(default=True)
    attendance_notifications = models.BooleanField(default=True)
    vehicle_notifications = models.BooleanField(default=True)
    payment_notifications = models.BooleanField(default=True)
    leave_notifications = models.BooleanField(default=True)
    hr_notifications = models.BooleanField(default=True)
    system_notifications = models.BooleanField(default=True)

    # Quiet hours
    quiet_hours_start = models.TimeField(null=True, blank=True)
    quiet_hours_end = models.TimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'notification_preferences'
