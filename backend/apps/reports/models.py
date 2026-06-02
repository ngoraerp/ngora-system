"""
NGORA Employee Reporting System
Weekly, Monthly, and Daily work logs
"""
from django.db import models
from django.contrib.auth import get_user_model
import uuid

User = get_user_model()


class EmployeeReport(models.Model):
    """Employee reports (weekly/monthly)"""
    REPORT_TYPES = [
        ('weekly', 'Weekly Report'),
        ('monthly', 'Monthly Report'),
        ('daily', 'Daily Work Log'),
        ('incident', 'Incident Report'),
        ('project', 'Project Report'),
    ]

    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('supervisor_review', 'Supervisor Review'),
        ('supervisor_rejected', 'Supervisor Rejected'),
        ('director_review', 'Director Review'),
        ('director_rejected', 'Director Rejected'),
        ('ceo_approval', 'CEO Approval'),
        ('ceo_rejected', 'CEO Rejected'),
        ('approved', 'Approved'),
        ('archived', 'Archived'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    employee = models.ForeignKey('hr.Employee', on_delete=models.CASCADE, related_name='reports')
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)

    # Report period
    period_start = models.DateField()
    period_end = models.DateField()

    # Content
    title = models.CharField(max_length=255)
    summary = models.TextField(help_text="Executive summary")

    # Weekly report sections
    tasks_completed = models.TextField(help_text="List of tasks completed during the period")
    challenges = models.TextField(blank=True, help_text="Challenges faced")
    achievements = models.TextField(blank=True, help_text="Key achievements")
    next_week_plan = models.TextField(blank=True, help_text="Plan for next period")

    # Monthly report sections
    kpis_achieved = models.JSONField(default=dict, help_text="KPIs with values")
    performance_analysis = models.TextField(blank=True)
    recommendations = models.TextField(blank=True)

    # Metrics
    hours_worked = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    tasks_count = models.IntegerField(default=0)
    meetings_attended = models.IntegerField(default=0)

    # Workflow
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='draft')
    submitted_at = models.DateTimeField(null=True, blank=True)

    # Approval chain
    supervisor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='supervised_reports')
    supervisor_reviewed_at = models.DateTimeField(null=True, blank=True)
    supervisor_comments = models.TextField(blank=True)
    supervisor_rating = models.IntegerField(null=True, blank=True, help_text="1-5 rating")

    director = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='directed_reports')
    director_reviewed_at = models.DateTimeField(null=True, blank=True)
    director_comments = models.TextField(blank=True)
    director_rating = models.IntegerField(null=True, blank=True)

    ceo = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='ceo_reports')
    ceo_approved_at = models.DateTimeField(null=True, blank=True)
    ceo_comments = models.TextField(blank=True)

    # Audit
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'employee_reports'
        ordering = ['-created_at']
        unique_together = ['employee', 'report_type', 'period_start']

    def __str__(self):
        return f"{self.employee.get_full_name()} - {self.get_report_type_display()} - {self.period_start}"

    @property
    def current_reviewer(self):
        """Determine who should review next based on status"""
        status_reviewers = {
            'submitted': 'supervisor',
            'supervisor_review': 'director',
            'director_review': 'ceo',
            'ceo_approval': 'ceo',
        }
        return status_reviewers.get(self.status)

    @property
    def is_editable(self):
        return self.status in ['draft', 'supervisor_rejected', 'director_rejected', 'ceo_rejected']


class ReportReview(models.Model):
    """Detailed review records for reports"""
    REVIEW_LEVELS = [
        ('supervisor', 'Supervisor'),
        ('director', 'Director'),
        ('ceo', 'CEO'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    report = models.ForeignKey(EmployeeReport, on_delete=models.CASCADE, related_name='reviews')
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='report_reviews')
    review_level = models.CharField(max_length=20, choices=REVIEW_LEVELS)

    action = models.CharField(max_length=20, choices=[
        ('approve', 'Approve'),
        ('reject', 'Reject'),
        ('request_changes', 'Request Changes'),
        ('forward', 'Forward'),
    ])

    comments = models.TextField()
    rating = models.IntegerField(null=True, blank=True)
    reviewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'report_reviews'
        ordering = ['-reviewed_at']


class ReportFile(models.Model):
    """Attachments to reports"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    report = models.ForeignKey(EmployeeReport, on_delete=models.CASCADE, related_name='files')
    file = models.FileField(upload_to='reports/%Y/%m/')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'report_files'
        ordering = ['-uploaded_at']
