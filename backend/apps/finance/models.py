"""
NGORA Finance & Payment Module
Budget review, payment processing, expense tracking
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
import uuid

User = get_user_model()


class BudgetPeriod(models.Model):
    """Financial year / budget period"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField()
    total_budget = models.DecimalField(max_digits=15, decimal_places=2)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'budget_periods'
        ordering = ['-start_date']

    def __str__(self):
        return self.name


class DepartmentBudget(models.Model):
    """Budget allocation per department"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    budget_period = models.ForeignKey(BudgetPeriod, on_delete=models.CASCADE, related_name='department_budgets')
    department = models.ForeignKey('hr.Department', on_delete=models.CASCADE, related_name='budgets')
    allocated_amount = models.DecimalField(max_digits=12, decimal_places=2)
    spent_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    remaining_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    class Meta:
        db_table = 'department_budgets'
        unique_together = ['budget_period', 'department']


class Payment(models.Model):
    """Payment processing"""
    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('finance_review', 'Finance Review'),
        ('director_approval', 'Director Approval'),
        ('ceo_approval', 'CEO Approval'),
        ('approved', 'Approved'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    ]

    PAYMENT_TYPES = [
        ('salary', 'Salary Payment'),
        ('allowance', 'Allowance'),
        ('activity', 'Activity Expense'),
        ('reimbursement', 'Reimbursement'),
        ('vendor', 'Vendor Payment'),
        ('contractor', 'Contractor Payment'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    payment_number = models.CharField(max_length=50, unique=True)

    # Payment details
    payment_type = models.CharField(max_length=20, choices=PAYMENT_TYPES)
    title = models.CharField(max_length=255)
    description = models.TextField()

    # Amount
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    currency = models.CharField(max_length=3, default='RWF')

    # Related entities
    employee = models.ForeignKey('hr.Employee', on_delete=models.SET_NULL, null=True, blank=True, related_name='payments')
    activity = models.ForeignKey('activities.Activity', on_delete=models.SET_NULL, null=True, blank=True, related_name='payments')
    vendor_name = models.CharField(max_length=255, blank=True)

    # Bank details
    bank_name = models.CharField(max_length=100, blank=True)
    bank_account = models.CharField(max_length=50, blank=True)
    bank_swift = models.CharField(max_length=20, blank=True)

    # Status and workflow
    status = models.CharField(max_length=30, choices=PAYMENT_STATUS, default='pending')

    # Approval chain
    requested_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='requested_payments')
    requested_at = models.DateTimeField(auto_now_add=True)

    finance_manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='finance_reviewed_payments')
    finance_reviewed_at = models.DateTimeField(null=True, blank=True)
    finance_comments = models.TextField(blank=True)

    director = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='directed_payments')
    director_approved_at = models.DateTimeField(null=True, blank=True)
    director_comments = models.TextField(blank=True)

    ceo = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='ceo_approved_payments')
    ceo_approved_at = models.DateTimeField(null=True, blank=True)
    ceo_comments = models.TextField(blank=True)

    # Execution
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='processed_payments')
    processed_at = models.DateTimeField(null=True, blank=True)
    transaction_reference = models.CharField(max_length=100, blank=True)

    # Proof of payment
    proof_of_payment = models.FileField(upload_to='payment_proofs/%Y/%m/', blank=True, null=True)
    proof_uploaded_at = models.DateTimeField(null=True, blank=True)
    proof_uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='uploaded_payment_proofs')

    # Verification
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_payments')
    verified_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'payments'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.payment_number} - {self.title} - {self.amount} {self.currency}"


class PaymentDocument(models.Model):
    """Supporting documents for payments"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=50, choices=[
        ('invoice', 'Invoice'),
        ('receipt', 'Receipt'),
        ('contract', 'Contract'),
        ('quote', 'Quotation'),
        ('approval', 'Approval Memo'),
        ('other', 'Other'),
    ])
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to='payment_docs/%Y/%m/')
    description = models.TextField(blank=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'payment_documents'
        ordering = ['-uploaded_at']


class ExpenseClaim(models.Model):
    """Employee expense claims"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    employee = models.ForeignKey('hr.Employee', on_delete=models.CASCADE, related_name='expense_claims')
    claim_number = models.CharField(max_length=50, unique=True)

    # Expense details
    expense_date = models.DateField()
    category = models.CharField(max_length=50, choices=[
        ('transport', 'Transport'),
        ('accommodation', 'Accommodation'),
        ('meals', 'Meals'),
        ('materials', 'Materials'),
        ('communication', 'Communication'),
        ('other', 'Other'),
    ])
    description = models.TextField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    # Related activity
    activity = models.ForeignKey('activities.Activity', on_delete=models.SET_NULL, null=True, blank=True)

    # Receipt
    receipt = models.FileField(upload_to='expense_receipts/%Y/%m/', blank=True, null=True)

    # Status
    status = models.CharField(max_length=30, choices=Payment.PAYMENT_STATUS, default='pending')

    # Approval
    supervisor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    supervisor_approved_at = models.DateTimeField(null=True, blank=True)

    finance_manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='finance_expense_approvals')
    finance_approved_at = models.DateTimeField(null=True, blank=True)

    # Payment reference
    payment = models.ForeignKey(Payment, on_delete=models.SET_NULL, null=True, blank=True, related_name='expense_claims')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'expense_claims'
        ordering = ['-created_at']
