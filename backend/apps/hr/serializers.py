"""
NGORA HR Serializers
"""
from rest_framework import serializers
from django.db import transaction
from .models import Department, Employee, EmployeeDocument, HRActionLog, Promotion
from apps.authentication.models import User, UserRole


class DepartmentSerializer(serializers.ModelSerializer):
    director_name = serializers.CharField(source='director.get_full_name', read_only=True)
    employee_count = serializers.IntegerField(source='employees.count', read_only=True)

    class Meta:
        model = Department
        fields = ['id', 'name', 'code', 'description', 'director', 'director_name',
                  'parent_department', 'employee_count', 'created_at', 'is_active']
        read_only_fields = ['id', 'created_at']


class EmployeeDocumentSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(source='uploaded_by.get_full_name', read_only=True)
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = EmployeeDocument
        fields = ['id', 'employee', 'document_type', 'title', 'file', 'file_url',
                  'description', 'uploaded_by', 'uploaded_by_name', 'uploaded_at', 'is_confidential']
        read_only_fields = ['id', 'uploaded_by', 'uploaded_at']

    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and request:
            return request.build_absolute_uri(obj.file.url)
        return None


class EmployeeListSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)
    supervisor_name = serializers.CharField(source='supervisor.get_full_name', read_only=True)
    primary_office_name = serializers.CharField(source='primary_office.name', read_only=True)
    status_display = serializers.CharField(source='get_employment_status_display', read_only=True)
    approval_display = serializers.CharField(source='get_approval_status_display', read_only=True)

    class Meta:
        model = Employee
        fields = ['id', 'employee_number', 'full_name', 'first_name', 'last_name',
                  'department', 'department_name', 'job_title', 'employment_status',
                  'status_display', 'approval_status', 'approval_display',
                  'supervisor', 'supervisor_name', 'primary_office', 'primary_office_name',
                  'date_joined', 'created_at']


class EmployeeDetailSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)
    supervisor_name = serializers.CharField(source='supervisor.get_full_name', read_only=True)
    primary_office_name = serializers.CharField(source='primary_office.name', read_only=True)
    secondary_office_name = serializers.CharField(source='secondary_office.name', read_only=True)
    documents = EmployeeDocumentSerializer(many=True, read_only=True)
    total_salary = serializers.DecimalField(source='get_total_salary', max_digits=12, decimal_places=2, read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)

    class Meta:
        model = Employee
        fields = ['id', 'user', 'user_email', 'employee_number', 'full_name',
                  'first_name', 'last_name', 'other_names', 'date_of_birth', 'gender',
                  'national_id', 'passport_number', 'marital_status',
                  'phone_primary', 'phone_secondary', 'email_personal', 'address',
                  'emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relation',
                  'department', 'department_name', 'job_title', 'employment_type', 'employment_status',
                  'date_joined', 'contract_end_date', 'supervisor', 'supervisor_name',
                  'salary_grade', 'basic_salary', 'allowances', 'total_salary',
                  'bank_name', 'bank_account',
                  'primary_office', 'primary_office_name', 'secondary_office', 'secondary_office_name',
                  'approval_status', 'approved_by', 'approved_at',
                  'documents', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at', 'approved_by', 'approved_at']


class EmployeeCreateSerializer(serializers.ModelSerializer):
    """HR Officer creates employee (draft status)"""
    documents = serializers.ListField(child=serializers.FileField(), write_only=True, required=False)
    document_types = serializers.ListField(child=serializers.CharField(), write_only=True, required=False)

    class Meta:
        model = Employee
        fields = ['employee_number', 'first_name', 'last_name', 'other_names',
                  'date_of_birth', 'gender', 'national_id', 'passport_number',
                  'marital_status', 'phone_primary', 'phone_secondary', 'email_personal',
                  'address', 'emergency_contact_name', 'emergency_contact_phone',
                  'emergency_contact_relation', 'department', 'job_title', 'employment_type',
                  'date_joined', 'contract_end_date', 'supervisor',
                  'salary_grade', 'basic_salary', 'allowances',
                  'bank_name', 'bank_account', 'primary_office', 'secondary_office',
                  'documents', 'document_types']

    def validate_employee_number(self, value):
        if Employee.objects.filter(employee_number=value).exists():
            raise serializers.ValidationError("Employee number already exists")
        return value

    def validate_national_id(self, value):
        if Employee.objects.filter(national_id=value).exists():
            raise serializers.ValidationError("National ID already registered")
        return value

    def create(self, validated_data):
        documents = validated_data.pop('documents', [])
        doc_types = validated_data.pop('document_types', [])

        validated_data['approval_status'] = 'draft'
        validated_data['created_by'] = self.context['request'].user

        with transaction.atomic():
            employee = Employee.objects.create(**validated_data)

            # Log creation
            HRActionLog.objects.create(
                employee=employee,
                action_type='create',
                performed_by=self.context['request'].user,
                new_values={'status': 'draft', 'data': str(validated_data)},
                ip_address=self.context['request'].META.get('REMOTE_ADDR')
            )

            # Handle documents
            for i, doc_file in enumerate(documents):
                doc_type = doc_types[i] if i < len(doc_types) else 'other'
                EmployeeDocument.objects.create(
                    employee=employee,
                    document_type=doc_type,
                    title=doc_file.name,
                    file=doc_file,
                    uploaded_by=self.context['request'].user
                )

        return employee


class EmployeeUpdateSerializer(serializers.ModelSerializer):
    """Update employee details"""
    class Meta:
        model = Employee
        fields = ['first_name', 'last_name', 'other_names', 'phone_primary',
                  'phone_secondary', 'email_personal', 'address', 'emergency_contact_name',
                  'emergency_contact_phone', 'emergency_contact_relation', 'department',
                  'job_title', 'employment_type', 'employment_status', 'contract_end_date',
                  'supervisor', 'salary_grade', 'basic_salary', 'allowances',
                  'bank_name', 'bank_account', 'primary_office', 'secondary_office']


class EmployeeApprovalSerializer(serializers.Serializer):
    """HR Manager approves/rejects employee"""
    action = serializers.ChoiceField(choices=['approve', 'reject', 'request_changes'])
    notes = serializers.CharField(required=False, allow_blank=True)

    def validate(self, data):
        if data['action'] == 'reject' and not data.get('notes'):
            raise serializers.ValidationError("Notes required when rejecting")
        return data


class HRActionLogSerializer(serializers.ModelSerializer):
    performed_by_name = serializers.CharField(source='performed_by.get_full_name', read_only=True)
    action_display = serializers.CharField(source='get_action_type_display', read_only=True)

    class Meta:
        model = HRActionLog
        fields = ['id', 'employee', 'action_type', 'action_display', 'performed_by',
                  'performed_by_name', 'performed_at', 'old_values', 'new_values', 'notes']
        read_only_fields = ['id', 'performed_at']


class PromotionSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.get_full_name', read_only=True)
    from_department_name = serializers.CharField(source='from_department.name', read_only=True)
    to_department_name = serializers.CharField(source='to_department.name', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.get_full_name', read_only=True)

    class Meta:
        model = Promotion
        fields = ['id', 'employee', 'employee_name', 'from_job_title', 'to_job_title',
                  'from_salary_grade', 'to_salary_grade', 'from_department', 'from_department_name',
                  'to_department', 'to_department_name', 'effective_date', 'approved_by',
                  'approved_by_name', 'approved_at', 'status']
        read_only_fields = ['id', 'approved_by', 'approved_at']
