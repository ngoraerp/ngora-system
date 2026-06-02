"""
NGORA Finance Serializers
"""
from rest_framework import serializers
from .models import BudgetPeriod, DepartmentBudget, Payment, PaymentDocument, ExpenseClaim


class BudgetPeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = BudgetPeriod
        fields = ['id', 'name', 'start_date', 'end_date', 'total_budget', 'is_active']


class DepartmentBudgetSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)
    budget_period_name = serializers.CharField(source='budget_period.name', read_only=True)
    utilization_percentage = serializers.SerializerMethodField()

    class Meta:
        model = DepartmentBudget
        fields = ['id', 'budget_period', 'budget_period_name', 'department', 'department_name',
                  'allocated_amount', 'spent_amount', 'remaining_amount', 'utilization_percentage']

    def get_utilization_percentage(self, obj):
        if obj.allocated_amount > 0:
            return round((obj.spent_amount / obj.allocated_amount) * 100, 2)
        return 0


class PaymentDocumentSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(source='uploaded_by.get_full_name', read_only=True)
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = PaymentDocument
        fields = ['id', 'payment', 'document_type', 'title', 'file', 'file_url',
                  'description', 'uploaded_by', 'uploaded_by_name', 'uploaded_at']
        read_only_fields = ['id', 'uploaded_by', 'uploaded_at']

    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and request:
            return request.build_absolute_uri(obj.file.url)
        return None


class PaymentListSerializer(serializers.ModelSerializer):
    requested_by_name = serializers.CharField(source='requested_by.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_type_display = serializers.CharField(source='get_payment_type_display', read_only=True)
    employee_name = serializers.CharField(source='employee.get_full_name', read_only=True)

    class Meta:
        model = Payment
        fields = ['id', 'payment_number', 'payment_type', 'payment_type_display',
                  'title', 'amount', 'currency', 'status', 'status_display',
                  'employee', 'employee_name', 'requested_by', 'requested_by_name',
                  'requested_at', 'processed_at']


class PaymentDetailSerializer(serializers.ModelSerializer):
    requested_by_name = serializers.CharField(source='requested_by.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_type_display = serializers.CharField(source='get_payment_type_display', read_only=True)
    employee_name = serializers.CharField(source='employee.get_full_name', read_only=True)

    finance_manager_name = serializers.CharField(source='finance_manager.get_full_name', read_only=True)
    director_name = serializers.CharField(source='director.get_full_name', read_only=True)
    ceo_name = serializers.CharField(source='ceo.get_full_name', read_only=True)
    processed_by_name = serializers.CharField(source='processed_by.get_full_name', read_only=True)
    verified_by_name = serializers.CharField(source='verified_by.get_full_name', read_only=True)

    proof_url = serializers.SerializerMethodField()
    documents = PaymentDocumentSerializer(many=True, read_only=True)

    class Meta:
        model = Payment
        fields = ['id', 'payment_number', 'payment_type', 'payment_type_display',
                  'title', 'description', 'amount', 'currency',
                  'employee', 'employee_name', 'activity', 'vendor_name',
                  'bank_name', 'bank_account', 'bank_swift',
                  'status', 'status_display',
                  'requested_by', 'requested_by_name', 'requested_at',
                  'finance_manager', 'finance_manager_name', 'finance_reviewed_at', 'finance_comments',
                  'director', 'director_name', 'director_approved_at', 'director_comments',
                  'ceo', 'ceo_name', 'ceo_approved_at', 'ceo_comments',
                  'processed_by', 'processed_by_name', 'processed_at', 'transaction_reference',
                  'proof_of_payment', 'proof_url', 'proof_uploaded_at', 'proof_uploaded_by',
                  'verified_by', 'verified_by_name', 'verified_at',
                  'documents', 'created_at', 'updated_at']

    def get_proof_url(self, obj):
        request = self.context.get('request')
        if obj.proof_of_payment and request:
            return request.build_absolute_uri(obj.proof_of_payment.url)
        return None


class PaymentCreateSerializer(serializers.ModelSerializer):
    documents = serializers.ListField(child=serializers.FileField(), write_only=True, required=False)
    document_titles = serializers.ListField(child=serializers.CharField(), write_only=True, required=False)

    class Meta:
        model = Payment
        fields = ['payment_type', 'title', 'description', 'amount', 'currency',
                  'employee', 'activity', 'vendor_name',
                  'bank_name', 'bank_account', 'bank_swift',
                  'documents', 'document_titles']

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero")
        return value


class PaymentApprovalSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=['approve', 'reject', 'request_changes'])
    comments = serializers.CharField(required=False, allow_blank=True)
    transaction_reference = serializers.CharField(required=False, allow_blank=True)


class ExpenseClaimSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    supervisor_name = serializers.CharField(source='supervisor.get_full_name', read_only=True)
    finance_manager_name = serializers.CharField(source='finance_manager.get_full_name', read_only=True)
    receipt_url = serializers.SerializerMethodField()

    class Meta:
        model = ExpenseClaim
        fields = ['id', 'claim_number', 'employee', 'employee_name', 'expense_date',
                  'category', 'category_display', 'description', 'amount',
                  'activity', 'receipt', 'receipt_url',
                  'status', 'status_display', 'supervisor', 'supervisor_name',
                  'supervisor_approved_at', 'finance_manager', 'finance_manager_name',
                  'finance_approved_at', 'payment', 'created_at', 'updated_at']
        read_only_fields = ['id', 'claim_number', 'created_at', 'updated_at']

    def get_receipt_url(self, obj):
        request = self.context.get('request')
        if obj.receipt and request:
            return request.build_absolute_uri(obj.receipt.url)
        return None


class ExpenseClaimCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpenseClaim
        fields = ['expense_date', 'category', 'description', 'amount', 'activity', 'receipt']

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero")
        return value
