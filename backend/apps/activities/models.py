"""
NGORA Activity Management System
Full lifecycle: Draft -> Supervisor -> Finance -> Director -> CEO -> Execution -> Completion -> Reporting
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
import uuid

User = get_user_model()


class Activity(models.Model):
    """Activity/Project management with approval workflow"""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('supervisor_review', 'Supervisor Review'),
        ('supervisor_rejected', 'Supervisor Rejected'),
        ('finance_review', 'Finance Review'),
        ('finance_rejected', 'Finance Rejected'),
        ('director_review', 'Director Review'),
        ('director_rejected', 'Director Rejected'),
        ('ceo_approval', 'CEO Approval'),
        ('ceo_rejected', 'CEO Rejected'),
        ('approved', 'Approved'),
        ('execution', 'In Execution'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    activity_number = models.CharField(max_length=50, unique=True, help_text="Auto-generated activity ID")

    # Basic info
    title = models.CharField(max_length=255)
    description = models.TextField()
    purpose = models.TextField()

    # Location and dates
    location = models.CharField(max_length=255)
    location_coordinates = models.CharField(max_length=100, blank=True, help_text="GPS coordinates")
    start_date = models.DateField()
    end_date = models.DateField()

    # Priority and type
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    activity_type = models.CharField(max_length=50, choices=[
        ('field_work', 'Field Work'),
        ('training', 'Training'),
        ('meeting', 'Meeting'),
        ('workshop', 'Workshop'),
        ('assessment', 'Assessment'),
        ('community', 'Community Engagement'),
        ('other', 'Other'),
    ])

    # Budget
    total_budget = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    budget_breakdown = models.JSONField(default=dict, help_text="Itemized budget breakdown")

    # Staff
    staff_involved = models.ManyToManyField('hr.Employee', related_name='activities', blank=True)
    supervisor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='supervised_activities')

    # Transport
    requires_transport = models.BooleanField(default=False)
    vehicle_assigned = models.ForeignKey('vehicles.Vehicle', on_delete=models.SET_NULL, null=True, blank=True, related_name='activities')
    driver_assigned = models.ForeignKey('vehicles.Driver', on_delete=models.SET_NULL, null=True, blank=True, related_name='activities')

    # Workflow status
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='draft')

    # Approval chain
    supervisor_approved_at = models.DateTimeField(null=True, blank=True)
    supervisor_comments = models.TextField(blank=True)

    finance_manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='finance_approved_activities')
    finance_reviewed_at = models.DateTimeField(null=True, blank=True)
    finance_comments = models.TextField(blank=True)
    budget_approved = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    director = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='directed_activities')
    director_approved_at = models.DateTimeField(null=True, blank=True)
    director_comments = models.TextField(blank=True)

    ceo = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='ceo_approved_activities')
    ceo_approved_at = models.DateTimeField(null=True, blank=True)
    ceo_comments = models.TextField(blank=True)

    # Execution tracking
    actual_start_date = models.DateTimeField(null=True, blank=True)
    actual_end_date = models.DateTimeField(null=True, blank=True)
    completion_percentage = models.IntegerField(default=0, validators=[MinValueValidator(0)])

    # Audit
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_activities')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'activities'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.activity_number} - {self.title}"

    @property
    def is_editable(self):
        return self.status in ['draft', 'supervisor_rejected', 'finance_rejected', 'director_rejected', 'ceo_rejected']

    @property
    def can_execute(self):
        return self.status == 'approved'

    @property
    def current_approver(self):
        approvers = {
            'draft': 'supervisor',
            'supervisor_review': 'supervisor',
            'finance_review': 'finance_manager',
            'director_review': 'director',
            'ceo_approval': 'ceo',
        }
        return approvers.get(self.status)

    @property
    def days_remaining(self):
        from datetime import date
        if self.end_date >= date.today():
            return (self.end_date - date.today()).days
        return 0


class ActivityApproval(models.Model):
    """Individual approval records"""
    APPROVAL_LEVELS = [
        ('supervisor', 'Supervisor'),
        ('finance', 'Finance Manager'),
        ('director', 'Director'),
        ('ceo', 'CEO'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, related_name='approvals')
    approver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activity_approvals')
    approval_level = models.CharField(max_length=20, choices=APPROVAL_LEVELS)

    action = models.CharField(max_length=20, choices=[
        ('approve', 'Approve'),
        ('reject', 'Reject'),
        ('request_changes', 'Request Changes'),
        ('forward', 'Forward'),
    ])

    comments = models.TextField(blank=True)
    budget_approved = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    approved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'activity_approvals'
        ordering = ['-approved_at']


class ActivityStaff(models.Model):
    """Staff participation in activities"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, related_name='activity_staff')
    employee = models.ForeignKey('hr.Employee', on_delete=models.CASCADE, related_name='activity_participations')
    role_in_activity = models.CharField(max_length=100, default='Participant')

    # Attendance during activity
    attended = models.BooleanField(default=False)
    check_in_time = models.DateTimeField(null=True, blank=True)
    check_out_time = models.DateTimeField(null=True, blank=True)

    # Performance
    tasks_completed = models.TextField(blank=True)
    performance_notes = models.TextField(blank=True)
    rating = models.IntegerField(null=True, blank=True, help_text="1-5 rating")

    class Meta:
        db_table = 'activity_staff'
        unique_together = ['activity', 'employee']


class ActivityBudget(models.Model):
    """Detailed budget items"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, related_name='budget_items')
    item_name = models.CharField(max_length=255)
    category = models.CharField(max_length=50, choices=[
        ('transport', 'Transport'),
        ('accommodation', 'Accommodation'),
        ('meals', 'Meals'),
        ('materials', 'Materials'),
        ('equipment', 'Equipment'),
        ('personnel', 'Personnel'),
        ('other', 'Other'),
    ])
    quantity = models.IntegerField(default=1)
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2)
    total_cost = models.DecimalField(max_digits=12, decimal_places=2)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'activity_budget'
        ordering = ['category', 'item_name']

    def save(self, *args, **kwargs):
        self.total_cost = self.quantity * self.unit_cost
        super().save(*args, **kwargs)


class ActivityReport(models.Model):
    """Post-activity report"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    activity = models.OneToOneField(Activity, on_delete=models.CASCADE, related_name='report')

    # Execution summary
    summary = models.TextField()
    objectives_achieved = models.TextField()
    challenges_faced = models.TextField(blank=True)
    lessons_learned = models.TextField(blank=True)

    # Outcomes
    beneficiaries_reached = models.IntegerField(default=0)
    outcomes = models.JSONField(default=dict, help_text="Measurable outcomes")

    # Financial reconciliation
    actual_expenses = models.DecimalField(max_digits=12, decimal_places=2)
    variance = models.DecimalField(max_digits=12, decimal_places=2)
    variance_explanation = models.TextField(blank=True)

    # Attachments
    photos = models.JSONField(default=list, help_text="List of photo URLs")
    documents = models.ManyToManyField('reports.ReportFile', blank=True)

    # Evaluation
    success_rating = models.IntegerField(null=True, blank=True, help_text="1-5 rating")
    evaluator = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    evaluated_at = models.DateTimeField(null=True, blank=True)

    submitted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='submitted_activity_reports')
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'activity_reports'
        ordering = ['-submitted_at']


class ActivityProgressUpdate(models.Model):
    """Progress updates during activity execution"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, related_name='progress_updates')
    update_text = models.TextField()
    progress_percentage = models.IntegerField(default=0)
    expenses_incurred = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    # Photos/evidence
    photos = models.JSONField(default=list)

    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'activity_progress_updates'
        ordering = ['-created_at']
