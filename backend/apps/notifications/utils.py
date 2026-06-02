"""
NGORA Notification Utilities
"""
from django.utils import timezone
from .models import Notification, NotificationPreference


def create_notification(user, title, message, notification_type='system', priority='normal', related_object=None, action_url=''):
    """Create a notification for a user"""

    # Check user preferences
    try:
        prefs = user.notification_preferences
        type_map = {
            'report_submission': prefs.report_notifications,
            'report_review': prefs.report_notifications,
            'report_status': prefs.report_notifications,
            'activity_approval': prefs.activity_notifications,
            'activity_status': prefs.activity_notifications,
            'attendance_alert': prefs.attendance_notifications,
            'vehicle_assignment': prefs.vehicle_notifications,
            'vehicle_maintenance': prefs.vehicle_notifications,
            'payment_request': prefs.payment_notifications,
            'payment_approval': prefs.payment_notifications,
            'payment_status': prefs.payment_notifications,
            'expense_claim': prefs.payment_notifications,
            'expense_status': prefs.payment_notifications,
            'leave_request': prefs.leave_notifications,
            'leave_status': prefs.leave_notifications,
            'hr_action': prefs.hr_notifications,
            'system': prefs.system_notifications,
        }

        if not type_map.get(notification_type, True):
            return None
    except NotificationPreference.DoesNotExist:
        pass

    # Create notification
    notification = Notification.objects.create(
        user=user,
        title=title,
        message=message,
        notification_type=notification_type,
        priority=priority,
        action_url=action_url
    )

    # Set related object if provided
    if related_object:
        notification.content_type = related_object._meta.model
        notification.object_id = related_object.id
        notification.save()

    # Send email if enabled (async via Celery in production)
    try:
        prefs = user.notification_preferences
        if prefs.email_enabled:
            send_email_notification.delay(notification.id)
    except:
        pass

    return notification


def mark_as_read(notification_id, user):
    """Mark notification as read"""
    try:
        notification = Notification.objects.get(id=notification_id, user=user)
        notification.is_read = True
        notification.read_at = timezone.now()
        notification.save()
        return notification
    except Notification.DoesNotExist:
        return None


def get_unread_count(user):
    """Get unread notification count for user"""
    return Notification.objects.filter(user=user, is_read=False).count()


def get_recent_notifications(user, limit=20):
    """Get recent notifications for user"""
    return Notification.objects.filter(user=user).order_by('-created_at')[:limit]


from celery import shared_task

@shared_task
def send_email_notification(notification_id):
    """Send email notification (async)"""
    from django.core.mail import send_mail
    from django.conf import settings

    try:
        notification = Notification.objects.get(id=notification_id)

        send_mail(
            subject=notification.title,
            message=notification.message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[notification.user.email],
            fail_silently=True
        )

        notification.email_sent = True
        notification.save()
    except Exception as e:
        print(f"Failed to send email notification: {e}")


@shared_task
def send_bulk_notification(user_ids, title, message, notification_type='system', priority='normal'):
    """Send notification to multiple users"""
    from django.contrib.auth import get_user_model
    User = get_user_model()

    for user_id in user_ids:
        try:
            user = User.objects.get(id=user_id)
            create_notification(
                user=user,
                title=title,
                message=message,
                notification_type=notification_type,
                priority=priority
            )
        except User.DoesNotExist:
            pass
