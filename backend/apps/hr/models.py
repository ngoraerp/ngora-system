"""
NGORA HR Management Module
Implements Separation of Duties between HR Officer and HR Manager
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import FileExtensionValidator
import uuid

User = get_user_model()


class Department(models.Model):
    """Organizational departments"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    director = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='directed_departments')
    parent_department = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='sub_departments')
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'departments'
        ordering = ['name']

    def __str__(self):
        return self.name


class Employee(models.Model):
    """Employee record with full HR data"""
    EMPLOYMENT_STATUS = [
        ('active', 'Active'),
        ('probation', 'Probation'),
        ('suspended', 'Suspended'),
        ('terminated', 'Terminated'),
        ('resigned', 'Resigned'),
        ('retired', 'Retired'),
    ]

    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
        ('prefer_not_to_say', 'Prefer not to say'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Link to user account
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employee_profile', null=True, blank=True)

    # Personal Details
    employee_number = models.CharField(max_length=50, unique=True)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    other_names = models.CharField(max_length=150, blank=True)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES)
    national_id = models.CharField(max_length=50, unique=True)
    passport_number = models.CharField(max_length=50, blank=True)
    marital_status = models.CharField(max_length=20, blank=True)

    # Contact
    phone_primary = models.CharField(max_length=20)
    phone_secondary = models.CharField(max_length=20, blank=True)
    email_personal = models.EmailField(blank=True)
    address = models.TextField()
    emergency_contact_name = models.CharField(max_length=150)
    emergency_contact_phone = models.CharField(max_length=20)
    emergency_contact_relation = models.CharField(max_length=50)

    # Employment
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='employees')
    job_title = models.CharField(max_length=150)
    employment_type = models.CharField(max_length=50, choices=[
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('contract', 'Contract'),
        ('intern', 'Intern'),
    ])
    employment_status = models.CharField(max_length=20, choices=EMPLOYMENT_STATUS, default='active')
    date_joined = models.DateField()
    contract_end_date = models.DateField(null=True, blank=True)

    # Reporting structure
    supervisor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='team_members')

    # Salary (encrypted or restricted access)
    salary_grade = models.CharField(max_length=20)
    basic_salary = models.DecimalField(max_digits=12, decimal_places=2)
    allowances = models.JSONField(default=dict, help_text="Housing, transport, etc.")
    bank_name = models.CharField(max_length=100)
    bank_account = models.CharField(max_length=50)

    # Office Assignment
    primary_office = models.ForeignKey('attendance.Office', on_delete=models.SET_NULL, null=True, blank=True, related_name='primary_employees')
    secondary_office = models.ForeignKey('attendance.Office', on_delete=models.SET_NULL, null=True, blank=True, related_name='secondary_employees')

    # Approval workflow status
    approval_status = models.CharField(max_length=20, choices=[
        ('draft', 'Draft'),
        ('pending_hr', 'Pending HR Review'),
        ('pending_manager', 'Pending Manager Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ], default='draft')

    # Audit fields
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_employees')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='updated_employees')
    updated_at = models.DateTimeField(auto_now=True)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_employees')
    approved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'employees'
        ordering = ['-created_at']
        permissions = [
            ('can_create_employee', 'Can create employee records'),
            ('can_approve_employee', 'Can approve employee onboarding'),
            ('can_view_salary', 'Can view salary information'),
            ('can_edit_salary', 'Can edit salary information'),
        ]

    def __str__(self):
        return f"{self.employee_number} - {self.get_full_name()}"

    def get_full_name(self):
        if self.other_names:
            return f"{self.first_name} {self.other_names} {self.last_name}"
        return f"{self.first_name} {self.last_name}"

    def get_total_salary(self):
        total = self.basic_salary
        for allowance in self.allowances.values():
            if isinstance(allowance, (int, float)):
                total += allowance
        return total

    @property
    def is_active_employee(self):
        return self.employment_status == 'active'


class EmployeeDocument(models.Model):
    """Employee documents (contracts, IDs, certificates)"""
    DOCUMENT_TYPES = [
        ('national_id', 'National ID'),
        ('passport', 'Passport'),
        ('contract', 'Employment Contract'),
        ('academic', 'Academic Certificate'),
        ('professional', 'Professional Certificate'),
        ('medical', 'Medical Record'),
        ('disciplinary', 'Disciplinary Record'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=30, choices=DOCUMENT_TYPES)
    title = models.CharField(max_length=255)
    file = models.FileField(
        upload_to='employee_docs/%Y/%m/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png'])]
    )
    description = models.TextField(blank=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_confidential = models.BooleanField(default=False)

    class Meta:
        db_table = 'employee_documents'
        ordering = ['-uploaded_at']


class HRActionLog(models.Model):
    """Audit log for all HR actions (Separation of Duties tracking)"""
    ACTION_TYPES = [
        ('create', 'Create Employee'),
        ('update', 'Update Employee'),
        ('approve', 'Approve Employee'),
        ('reject', 'Reject Employee'),
        ('promote', 'Promote Employee'),
        ('terminate', 'Terminate Employee'),
        ('salary_change', 'Salary Change'),
        ('office_assign', 'Office Assignment'),
        ('document_upload', 'Document Upload'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='hr_logs')
    action_type = models.CharField(max_length=30, choices=ACTION_TYPES)
    performed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='hr_actions')
    performed_at = models.DateTimeField(auto_now_add=True)
    old_values = models.JSONField(default=dict, null=True, blank=True)
    new_values = models.JSONField(default=dict, null=True, blank=True)
    notes = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        db_table = 'hr_actions_log'
        ordering = ['-performed_at']


class Promotion(models.Model):
    """Employee promotion records"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='promotions')
    from_job_title = models.CharField(max_length=150)
    to_job_title = models.CharField(max_length=150)
    from_salary_grade = models.CharField(max_length=20)
    to_salary_grade = models.CharField(max_length=20)
    from_department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='promotions_from')
    to_department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='promotions_to')
    effective_date = models.DateField()
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='approved_promotions')
    approved_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ], default='pending')

    class Meta:
        db_table = 'promotions'
        ordering = ['-effective_date']
